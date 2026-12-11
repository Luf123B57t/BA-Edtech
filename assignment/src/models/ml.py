"""TASK-205 fixed-recipe lag ML. Preparation is separate from user-run training.

Only the declared category prefix supplies labels; recursive state consumes the
model's own prior predictions. No outcome access, metrics or test unlock.
"""
from __future__ import annotations

import importlib.metadata
import json
from contextlib import contextmanager
import os
from pathlib import Path
import re
import time
import warnings

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits

from src.features import build as fe
from src.evaluation import splits as sp
from src.models import baselines as bs

VERSION = "TASK205-category-HistGB-v1"
MODEL = "HistGradientBoostingRegressor_fixed_seed42"
CLOSURE = "reports/task204-verification-closure.md"
CLOSURE_SHA256 = "b257e19de33011f11d6a647a86e0b8ee3d579ba16eb3eeb5bbdea3186c1eed9c"
SOURCE_PATHS = ("src/models/ml.py", "tests/test_ml.py", "scripts/run_task205_ml.py")
SCHEMA = {**bs.SCHEMA, "prediction": "float64", "fold_id": "string", "protocol": "string"}


class MLError(ValueError):
    """Schema, eligibility, temporal or ML contract failure."""


def require(condition, message):
    if not condition:
        raise MLError(message)


def recipe():
    return {"model": MODEL, "params": {
        "loss": "squared_error", "learning_rate": 0.05, "max_iter": 80,
        "max_leaf_nodes": 15, "min_samples_leaf": 10, "l2_regularization": 1.0,
        "categorical_features": None, "early_stopping": False, "random_state": 42,
        "warm_start": False}, "minimum_training_rows": 32,
        "features": list(fe.NUMERIC), "categorical": "train_only_one_hot_published_domain",
        "preprocessing": "identity_tree_train_only", "thread_limit": 1, "loky_max_cpu_count": 1,
        "postprocess": "max(prediction,0);float64;no rounding", "fallback": "NONE_FAIL_EXPLICITLY",
        "selection": "FIXED_BEFORE_RUN_NO_OUTCOME_TUNING", "forecasting": "recursive_original_origin"}


def semantic_view(value):
    volatile = {"runtime_seconds", "pipeline_runtime_seconds", "started_utc", "finished_utc"}
    if isinstance(value, dict):
        return {k: semantic_view(v) for k, v in value.items() if k not in volatile}
    if isinstance(value, list):
        return [semantic_view(v) for v in value]
    return value


@contextmanager
def single_thread_runtime():
    # Explicit joblib cap avoids first-fit physical-core probing in restricted
    # macOS environments. Restore the caller's environment even on fit failure.
    previous = os.environ.get("LOKY_MAX_CPU_COUNT")
    os.environ["LOKY_MAX_CPU_COUNT"] = str(recipe()["loky_max_cpu_count"])
    try:
        with threadpool_limits(limits=recipe()["thread_limit"]):
            yield
    finally:
        if previous is None:
            os.environ.pop("LOKY_MAX_CPU_COUNT", None)
        else:
            os.environ["LOKY_MAX_CPU_COUNT"] = previous


def _calendar(data):
    needed = {*fe.KEYS, fe.TARGET, "time_index", "event_known_at", *fe.FLAGS}
    require(needed.issubset(data), "Missing ML schema columns")
    require(data.scenario_id.eq("SIM_42_MAIN").all() and not data.empty, "Mixed/unsupported scenario")
    require(data.published_domain.nunique() == 1 and data.published_domain.iloc[0] in fe.MEMBERS,
            "ML history must contain one category")
    require(pd.api.types.is_datetime64_ns_dtype(data.date.dtype) and data.date.dt.tz is None
            and data.date.eq(data.date.dt.normalize()).all(), "Invalid daily date dtype")
    require(data.time_index.dtype.kind in "iu" and data.time_index.ge(0).all(), "Invalid time index")
    require(data.date.eq(sp.ANCHOR + pd.to_timedelta(data.time_index, unit="D")).all(), "Date/index mismatch")
    require(str(data.event_known_at.dtype) == "datetime64[ns, UTC]", "event_known_at must be UTC ns timestamps")
    require(all(data[flag].isin([0, 1]).all() for flag in fe.FLAGS), "Invalid event flag")
    try:
        fe._calendar_rows(data)
    except fe.FeatureError as error:
        raise MLError(str(error)) from error


def prepare_history(data, *, origin, horizon):
    """No model fit. Filter actuals before conversion, then fit train-only encoding."""
    require(type(horizon) is int and 1 <= horizon <= 56, "Horizon must be integer1..56")
    try:
        origin = fe.day(origin)
        _calendar(data)
        prefix = data.loc[data.date.le(origin)].copy()
        bs._history(prefix, origin, "naive")
        require(prefix.time_index.min() == 0, "Incomplete scenario prefix")
        future = data.loc[data.date.gt(origin) & data.date.le(origin + pd.Timedelta(days=horizon))]
        require(len(future) == horizon, "Incomplete future calendar")
        require(future.event_known_at.le(fe.end_of_day(origin)).all(), "Schedule unknown at original origin")
        built = fe.training_features(prefix, origin)
        train = built.loc[built.feature_ready].copy()
        require(len(train) >= recipe()["minimum_training_rows"], "Insufficient eligible training history")
        transform = fe.FeaturePreprocessor(scaling="identity").fit(train, origin)
        X = transform.transform(train, as_of=origin)
        y = train[fe.TARGET].to_numpy(dtype=float)
    except (fe.FeatureError, bs.BaselineError) as error:
        raise MLError(str(error)) from error
    state = {"training_rows": len(train), "prefix_rows": len(prefix),
             "cold_start_rows": int(built.time_index.lt(max(fe.LAGS)).sum()),
             "unknown_schedule_rows": int((~built.feature_ready & built.time_index.ge(max(fe.LAGS))).sum()),
             "training_date_min": train.date.min().isoformat(), "training_date_max": train.date.max().isoformat(),
             "training_feature_as_of_max": train.feature_as_of.max().isoformat(),
             "preprocessor": transform.manifest(), "predictor_columns": list(X.columns),
             "training_features_sha256": bs.fingerprint(X.to_numpy().tolist()),
             "training_labels_sha256": bs.fingerprint(y.tolist())}
    return transform, X, y, state


def fit_history(data, *, origin, horizon):
    transform, X, y, state = prepare_history(data, origin=origin, horizon=horizon)
    origin = fe.day(origin)
    result = {"fit_status": "MODEL_FIT_FAILED", "ml_success": False, "fit_completed": False,
              "failure_phase": "FIT", "error": None, "fallback": None, "forecast": None,
              "params": None, "model_state": None, "training": state, "warnings": [],
              "clipped_prediction_count": 0}
    start = time.perf_counter()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            with single_thread_runtime():
                model = HistGradientBoostingRegressor(**recipe()["params"])
                model.fit(X, y)
                result.update(fit_completed=True, failure_phase="FORECAST", params=model.get_params(),
                              model_state={"n_iter": int(model.n_iter_), "n_features": int(model.n_features_in_)})
                def predict(batch):
                    values = np.asarray(model.predict(transform.transform(batch, as_of=origin)), dtype=float)
                    require(values.shape == (len(batch),) and np.isfinite(values).all(), "Invalid ML prediction")
                    result["clipped_prediction_count"] += int((values < 0).sum())
                    return np.maximum(values, 0)
                path = fe.recursive_feature_path(data, origin, horizon, predict)
            frame = pd.DataFrame({"scenario_id": path.scenario_id, "published_domain": path.published_domain,
                                  "model": MODEL, "origin": int((origin-sp.ANCHOR).days),
                                  "origin_date": origin, "as_of_utc": fe.end_of_day(origin), "horizon": horizon,
                                  "horizon_day": path.horizon_day, "date": path.date, "prediction": path.prediction,
                                  "fold_id": "UNASSIGNED_SINGLE_HISTORY", "protocol": f"H{horizon}"}).astype(SCHEMA)
            transport = {"schema": {c: str(t) for c, t in frame.dtypes.items()}, "metadata": {
                "version": VERSION, "seed": 42, "recipe_sha256": bs.fingerprint(recipe()),
                "provenance": "DERIVED_FROM_SYNTHETIC_HISTORY", "units": "registrations/category/day",
                "history_max_actual_date": origin.isoformat(), "future_actuals_used": False,
                "event_schedule_as_of_utc": fe.end_of_day(origin).isoformat(),
                "feature_path_sha256": bs.fingerprint(path[list(fe.NUMERIC)].to_numpy().tolist())},
                "rows": json.loads(frame.to_json(orient="records", date_format="iso", date_unit="ns", double_precision=15))}
            result.update(fit_status="ML_FIT_SUCCESS", ml_success=True, failure_phase=None, forecast=transport)
        except Exception as error:
            result["error"] = {"type": type(error).__name__, "message": str(error)}
        finally:
            result["warnings"] = [{"category": w.category.__name__, "message": str(w.message)} for w in caught]
    result["runtime_seconds"] = time.perf_counter() - start
    return result


def fit_fold(data, fold):
    fold.validate()
    require(fold.stage != "test", "FINAL_TEST_LOCKED")
    try:
        bs.fold_history(data, fold)  # Validate scope/prefix before handing targets to features.
    except bs.BaselineError as error:
        raise MLError(str(error)) from error
    selected = data.loc[data.scenario_id.eq(fold.scenario_id) & data.published_domain.eq(fold.category)].copy()
    result = fit_history(selected, origin=sp.index_day(fold.origin), horizon=fold.horizon)
    if result["forecast"]:
        for point in result["forecast"]["rows"]:
            point["fold_id"] = fold.fold_id
    return result


def evaluate_design(data, progress=lambda row: None):
    """Full72fold training: invoked by user --run / manual full tests only."""
    rows = []
    for fold in sp.folds():
        row = {"fold_id": fold.fold_id, "origin_id": fold.origin_id, "scenario_id": fold.scenario_id,
               "published_domain": fold.category, "stage": fold.stage, "origin": fold.origin,
               "horizon": fold.horizon, "target_start": fold.origin+1, "target_end": fold.origin+fold.horizon,
               "fit_status": "FINAL_TEST_LOCKED", "ml_success": False, "eligible": None,
               "forecast": None, "params": None, "runtime_seconds": None, "error": None, "fallback": None,
               "scoring": "NOT_SCORED_LOCKED_OR_DEFERRED"}
        if fold.stage != "test":
            try:
                row.update(fit_fold(data, fold), eligible=True)
            except MLError as error:
                row.update(fit_status="INELIGIBLE_NO_IMPUTATION", eligible=False,
                           error={"type": type(error).__name__, "message": str(error)})
        rows.append(row)
        progress(row)
    counts = {"folds": len(rows), "eligible": sum(r["eligible"] is True for r in rows),
              "ineligible": sum(r["eligible"] is False for r in rows),
              "success": sum(r["ml_success"] for r in rows),
              "failed": sum(r["fit_status"] == "MODEL_FIT_FAILED" for r in rows), "fallback": 0,
              "locked": sum(r["fit_status"] == "FINAL_TEST_LOCKED" for r in rows),
              "predictions": sum(len(r["forecast"]["rows"]) for r in rows if r["forecast"])}
    complete = counts == {"folds": 78, "eligible": 72, "ineligible": 0, "success": 72,
                           "failed": 0, "fallback": 0, "locked": 6, "predictions": 2688}
    return {"version": VERSION, "recipe": recipe(), "recipe_sha256": bs.fingerprint(recipe()),
            "schema": SCHEMA, "rows": rows, "counts": counts, "coverage_check": "PASS" if complete else "FAIL",
            "E-208": "NOT_VERIFIED_PENDING_REVIEW", "final_test": "LOCKED", "outcome_reads": 0,
            "metrics": "NOT_RUN_TASK206", "calibration": "NOT_ESTABLISHED", "n_effective": "UNKNOWN"}


def protected_pins(root):
    require(fe.sha256(root/CLOSURE) == CLOSURE_SHA256, "TASK-204 closure SHA mismatch")
    pins = dict(re.findall(r'^\| `([^`]+)` \| `([a-f0-9]{64})` \|$', (root/CLOSURE).read_text(), re.M))
    require(len(pins) == 65, "Incomplete protected baseline")
    pins[CLOSURE] = CLOSURE_SHA256
    return pins


def measured_hashes(root, pins):
    return {p: fe.sha256(root/p) for p in pins}


def preflight(root):
    """Read hashes/schema/calendar only. No target column read or model fit."""
    root = Path(root).resolve()
    pins = protected_pins(root)
    require(measured_hashes(root, pins) == pins, "Protected SHA mismatch")
    approved = json.loads((root/sp.OUTPUTS[0]).read_text())
    sp.validate_plan((root/'specs/plan.md').read_text())
    require([f.fold_id for f in sp.folds()] == [r["fold_id"] for r in approved["rows"]], "Fold plan mismatch")
    path = root/fe.OUTPUT
    schema = pq.read_schema(path)
    require(len(schema) == 14 and fe.TARGET in schema.names and str(schema.field(fe.TARGET).type) == "int64",
            "Category schema mismatch")
    require(pq.read_metadata(path).num_rows == 2192, "Category row count mismatch")
    columns = [*fe.KEYS, "time_index", "event_known_at", *fe.FLAGS, "member_count"]
    calendar = pq.read_table(path, columns=columns).to_pandas()
    sp._calendar(calendar)
    return {"status": "DRY_RUN_PASS_NO_TRAINING", "protected_pins": pins,
            "source_hashes": measured_hashes(root, SOURCE_PATHS),
            "runtime_versions": {p: importlib.metadata.version(p) for p in (
                "scikit-learn", "numpy", "pandas", "pyarrow", "threadpoolctl")},
            "folds": 78, "planned_non_test_fits": 72, "final_test_locked": 6,
            "planned_predictions": 2688, "semantic_target_reads": 0,
            "recipe_sha256": bs.fingerprint(recipe())}


def prepared_report():
    return """# TASK-205 — PREPARED_NOT_TRAINED

**TASK-205 TODO/PREPARED; E-208 NOT_RUN/NOT_VERIFIED. STOP_BEFORE_TASK205_TRAINING.**

HistGradientBoostingRegressor fixed seed42,early_stopping=False; learning_rate0.05,max_iter80,max_leaf_nodes15,min_samples_leaf10,l2_regularization1.0. No hyperparameter search/outcome selection. Single-thread threadpool limit for reproducibility. No ML full training/backtest executed during preparation.

Primary targets: STEM/Social Sciences at grain scenario_id/published_domain/date,category_enrollments. Fixed H28/H56:78fold entries,planned72 non-test fits/2688predictions,6test entries LOCKED. These are plans,not measured ML success counts.

Features: lag1/7/14/28,shifted rolling7/28,weekday/month/time_index,semester/holiday/campaign flags only known by original origin. Train-only per-category identity preprocessing and one-hot encoding. Minimum32 ready training rows;28cold-start rows excluded;unknown historical schedule rows explicitly counted. Missing/gap/duplicate/invalid targets fail,no imputation. Future schedule unknown at origin fails eligibility before fitting.

Recursive h1..H appends prior model predictions;never observed future target. expected_rate/noise_component/hidden factors/student fields prohibited. Fit failure logged MODEL_FIT_FAILED with phase/type/message/runtime;no fallback and no fake ML success. All calibration/diagnostic predictions remain unscored fixed-recipe candidates. No AccessLedger unlock/outcome reads,metrics/intervals/model selection/TASK-206.

When user runs scripts/run_task205_ml.py --run: default reports/ml-models.json,reports/ml.md,reports/task205-run/summary.json,reports/task205-run/train.log. Runner replaces only this exact prepared report;otherwise existing outputs fail,including prior run directory. --output-dir changes report directory (use a fresh temporary directory for replay). --dry-run writes no files and fits nothing.

Runner train.log has its own file handler;Terminal tee must use reports/task205-checks/training-console.log to avoid conflict. User tests save reports/task205-checks/pytest.log and pytest.xml. Dependency/dry-run output can be saved to reports/task205-checks/dry-run.log. See current review-report for executed preparation checks;full tests/training E-208 remain NOT_VERIFIED until user execution and review.

Only measured runtime/start/finish fields excluded for future semantic replay. Predictions/params/schema/preprocessor states/recipe/source/protected hashes must match. No nominal calibration/accuracy/external-validity claim;H28K18/H56K7,n_effective UNKNOWN. Rubric/submission PENDING,Q-011 ASSUMED,cloud/publication DEFERRED.
"""


def render_run_report(result):
    return ("# TASK-205 — User-run ML outputs, pending review\n\n"
            "E-208 NOT_VERIFIED_PENDING_REVIEW; project task status is not changed by this runner.\n"
            "All predictions are unscored; final test LOCKED. No TASK-206/selection/calibration.\n\n```json\n"
            + json.dumps({k: v for k, v in result.items() if k not in (
                "rows", "protected_before_sha256", "protected_after_sha256")},
                         ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
            + "\n```\n\n[Fold-level model manifest](ml-models.json); [small summary](task205-run/summary.json).\n")
