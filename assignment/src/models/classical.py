"""TASK-204: fixed-recipe ETS(A,N,N), prefix-only fits and explicit failures.

Statsmodels SimpleExpSmoothing fits level states with fixed alpha, known initial
level and no optimizer. Calibration/diagnostic forecasts are unscored candidate
outputs, never residual evidence or permission to unlock the final test.
"""
from __future__ import annotations

import argparse
import importlib.metadata
import json
from pathlib import Path
import time
import warnings

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import SimpleExpSmoothing

from src.models import baselines as bs
from src.evaluation import splits as sp
from src.features import build as fe

VERSION = "TASK204-category-ETS-v1"
MODEL = "ETS_ANN_SES_FIXED_ALPHA_0.2"
OUTPUTS = ("reports/classical-models.json", "reports/classical.md")
SCHEMA = {**bs.SCHEMA, "prediction": "float64"}


class ClassicalError(ValueError):
    """Invalid classical-model inputs or output contract."""


def require(condition, message):
    if not condition:
        raise ClassicalError(message)


def recipe():
    """Chosen before evaluation; return a fresh value, not a tunable global dict."""
    return {"family": "ETS(A,N,N)", "implementation": "statsmodels.tsa.holtwinters.SimpleExpSmoothing",
            "smoothing_level": 0.2, "optimized": False, "initialization_method": "known",
            "initial_level": "first_observed_prefix_value", "remove_bias": False,
            "trend": None, "seasonality": None, "minimum_history": 2,
            "postprocess": "maximum(raw_forecast,0); float64; no rounding",
            "fallback": "seasonal_naive_7_if_history_ge7_else_naive",
            "selection": "PREDECLARED_CODE_FIXED_NO_OUTCOME_SELECTION"}


def semantic_view(value):
    """Measured timings vary; every other saved field must replay identically."""
    timing = {"runtime_seconds", "fallback_runtime_seconds", "pipeline_runtime_seconds"}
    if isinstance(value, dict):
        return {k: semantic_view(v) for k, v in value.items() if k not in timing}
    if isinstance(value, list):
        return [semantic_view(v) for v in value]
    return value


def _fit_values(values, horizon):
    config = recipe()
    # A genuine statsmodels fit, not a renamed baseline or a hand-coded substitute.
    fitted = SimpleExpSmoothing(values.astype(float), initialization_method="known",
                                initial_level=float(values[0])).fit(
        smoothing_level=config["smoothing_level"], optimized=False, remove_bias=False)
    raw = np.asarray(fitted.forecast(horizon), dtype=float)
    require(raw.shape == (horizon,) and np.isfinite(raw).all(), "Invalid/nonfinite ETS forecast")
    params = {"smoothing_level": float(fitted.params["smoothing_level"]),
              "initial_level": float(fitted.params["initial_level"]),
              "final_level": float(np.asarray(fitted.level)[-1])}
    require(all(np.isfinite(v) for v in params.values()), "Invalid ETS parameters")
    return np.maximum(raw, 0), params, int((raw < 0).sum())


def fit_history(history, *, origin, horizon):
    """Fit one contiguous observed category prefix; never validate future targets.

    Invalid inputs raise before fitting and receive no fallback. Fit/forecast
    exceptions are recorded separately, with an explicitly named baseline fallback.
    """
    require(type(horizon) is int and 1 <= horizon <= 56, "Horizon must be integer 1..56")
    try:
        prefix, values = bs._history(history, origin, "naive")
    except bs.BaselineError as error:
        raise ClassicalError(str(error)) from error
    require(len(prefix) >= recipe()["minimum_history"], "Insufficient ETS history")
    warning_records = []
    start = time.perf_counter()
    failure = None
    params, clipped = None, None
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            predictions, params, clipped = _fit_values(values, horizon)
        except Exception as error:
            failure = {"type": type(error).__name__, "message": str(error)}
        finally:
            warning_records = [{"category": w.category.__name__, "message": str(w.message)} for w in caught]
    elapsed = time.perf_counter() - start
    result = {"fit_status": "MODEL_FIT_FAILED" if failure else "CLASSICAL_FIT_SUCCESS",
              "classical_success": failure is None, "error": failure, "warnings": warning_records,
              "runtime_seconds": elapsed, "fallback_runtime_seconds": 0.0,
              "params": params, "clipped_prediction_count": clipped,
              "prediction_source": "CLASSICAL_ETS", "fallback_model": None}
    if failure:
        fallback_start = time.perf_counter()
        fallback = "seasonal_naive_7" if len(prefix) >= 7 else "naive"
        fallback_frame = bs.forecast_history(prefix, origin=origin, horizon=horizon, model=fallback)
        predictions = fallback_frame.prediction.to_numpy(dtype=float)
        result.update(prediction_source="FALLBACK_BASELINE", fallback_model=fallback,
                      fallback_runtime_seconds=time.perf_counter() - fallback_start)
    frame = pd.DataFrame({"scenario_id": prefix.scenario_id.iloc[0],
                          "published_domain": prefix.published_domain.iloc[0],
                          "model": MODEL if not failure else f"FALLBACK_BASELINE:{result['fallback_model']}",
                          "origin": int((origin - sp.ANCHOR).days), "origin_date": origin,
                          "as_of_utc": fe.end_of_day(origin), "horizon": horizon,
                          "horizon_day": np.arange(1, horizon + 1, dtype=np.int64),
                          "date": pd.date_range(origin + pd.Timedelta(days=1), periods=horizon),
                          "prediction": predictions}).astype(SCHEMA)
    frame.attrs = {"version": VERSION, "provenance": "DERIVED_FROM_SYNTHETIC_HISTORY",
                   "units": "registrations/category/day", "history_rows": len(prefix),
                   "history_start": prefix.date.iloc[0].isoformat(),
                   "history_max_actual_date": origin.isoformat(), "future_actuals_used": False,
                   "calendar_event_features_used": False, "preprocessing": "identity_no_fitted_transform",
                   "recipe_sha256": bs.fingerprint(recipe())}
    result["forecast"] = {"schema": {c: str(t) for c, t in frame.dtypes.items()},
                          "metadata": frame.attrs,
                          "rows": json.loads(frame.to_json(orient="records", date_format="iso",
                                                           date_unit="ns", double_precision=15))}
    return result


def fit_fold(data, fold):
    fold.validate()
    require(fold.stage != "test", "FINAL_TEST_LOCKED")
    try:
        prefix = bs.fold_history(data, fold)
    except bs.BaselineError as error:
        raise ClassicalError(str(error)) from error
    return fit_history(prefix, origin=sp.index_day(fold.origin), horizon=fold.horizon)


def evaluate_design(data):
    rows = []
    for fold in sp.folds():
        row = {"fold_id": fold.fold_id, "origin_id": fold.origin_id,
               "scenario_id": fold.scenario_id, "published_domain": fold.category,
               "stage": fold.stage, "horizon": fold.horizon, "origin": fold.origin,
               "train_cutoff": fold.origin,
               "knowledge_cutoff_utc": fe.end_of_day(sp.index_day(fold.origin)).isoformat(),
               "target_start": fold.origin + 1, "target_end": fold.origin + fold.horizon,
               "eligible": None, "fit_status": "FINAL_TEST_LOCKED",
               "classical_success": False, "prediction_source": None,
               "params": None, "forecast": None, "runtime_seconds": None,
               "fallback_runtime_seconds": None, "error": None, "warnings": [],
               "scoring": "NOT_SCORED_LOCKED_OR_DEFERRED"}
        if fold.stage != "test":
            try:
                row.update(fit_fold(data, fold), eligible=True)
            except ClassicalError as error:
                row.update(eligible=False, fit_status="INELIGIBLE_NO_IMPUTATION",
                           error={"type": type(error).__name__, "message": str(error)})
        rows.append(row)
    successful = sum(r["classical_success"] for r in rows)
    eligible = sum(r["eligible"] is True for r in rows)
    counts = {"folds": len(rows), "eligible_non_test": eligible,
              "ineligible_non_test": sum(r["eligible"] is False for r in rows),
              "locked": sum(r["fit_status"] == "FINAL_TEST_LOCKED" for r in rows),
              "classical_fit_success": successful,
              "classical_fit_failed": sum(r["fit_status"] == "MODEL_FIT_FAILED" for r in rows),
              "fallback": sum(r["prediction_source"] == "FALLBACK_BASELINE" for r in rows),
              "predictions": sum(len(r["forecast"]["rows"]) for r in rows if r["forecast"])}
    return {"version": VERSION, "model": MODEL, "target": fe.TARGET,
            "scope": "aggregate_series", "recipe": recipe(), "recipe_sha256": bs.fingerprint(recipe()),
            "schema": SCHEMA, "counts": counts, "rows": rows,
            "E-207": "PASS" if successful == eligible == 72 and counts["ineligible_non_test"] == 0 else "FAIL",
            "final_test": "LOCKED", "outcome_reads": 0, "metrics": "NOT_RUN_TASK206",
            "calibration": "NOT_ESTABLISHED", "n_effective": "UNKNOWN",
            "AccessLedger": "NO_OUTCOME_ACCESS_OR_UNLOCK; FIXED_RECIPE_PREFIX_FITS_ONLY",
            "determinism": "EXACT_SEMANTIC_REPLAY_EXCLUDING_MEASURED_TIMINGS"}


def render_report(result):
    lines = ["# TASK-204 — Fixed-recipe classical forecasting", "",
             f"E-207 execution status: **{result['E-207']}**. Real statsmodels SimpleExpSmoothing / ETS(A,N,N); alpha=0.2 fixed,known initial level=first prefix observation,optimized=False.",
             "Recipe chosen before fits without outcome/model selection; per-origin refits update states only. No seasonal/trend term; model fit is not a superiority/accuracy claim.",
             "Two published domains STEM/Social Sciences; target category_enrollments (SYNTHETIC), units registrations/category/day; forecasts DERIVED_FROM_SYNTHETIC_HISTORY.",
             "Final-test folds LOCKED: no fits/predictions/outcomes. Non-test calibration/diagnostic forecasts are unscored fixed-recipe candidate outputs, not calibration residuals or selection evidence.",
             "No outcomes accessed, no AccessLedger unlock/fabricated receipts. Input semantic target reads<=927; each fit isolates category and prefix<=original origin. Global file hashes read bytes, not outcome labels.",
             "Identity preprocessing, no future events/latent factors/noise/expected_rate. Nonnegative clamp max(raw,0),float64,no rounding; per-fold clamp counts saved.",
             "Invalid history fails eligibility without imputation/fallback. Fit/forecast failure: MODEL_FIT_FAILED + type/message/runtime/warnings; optional served prediction explicitly FALLBACK_BASELINE and never counted classical success.",
             "All fit timings are measured perf_counter seconds, excluded from semantic replay; params/predictions/schema/provenance/warnings/status/recipe hashes must match exactly. Full runtime-containing artifact bytes are not promised identical.",
             "39 origin/protocol IDs and two correlated categories are not independent replications. H28 K18/H56 K7,n_effective UNKNOWN,calibration NOT_ESTABLISHED; no intervals/coverage/robust superiority/external validity claim.",
             "Q-004 rubric/submission PENDING,Q-011 ASSUMED,cloud/publication DEFERRED. TASK-205/206 NOT_RUN; final model selection NOT_RUN.", "",
             "## Configuration / counts / provenance", "", "```json",
             json.dumps({k: v for k, v in result.items() if k != "rows"}, sort_keys=True,
                        ensure_ascii=False, indent=2, allow_nan=False), "```", "",
             "[Machine artifact](classical-models.json) contains all78 fold rows, typed forecast transports,active fitted parameters,final level,history provenance,warnings,error/fallback ledger and actual runtime.", "",
             "| Fold ID | Train cutoff | Target indices | Fit status | Source | Seconds | Forecast rows |", "|---|---|---|---|---|---|---|"]
    for r in result["rows"]:
        lines.append(f"| {r['fold_id']} | {r['train_cutoff']} | {r['target_start']}..{r['target_end']} | {r['fit_status']} | {r['prediction_source']} | {r['runtime_seconds']} | {len(r['forecast']['rows']) if r['forecast'] else 0} |")
    return "\n".join(lines) + "\n"


def run_pipeline(root, output_root=None):
    root = Path(root).resolve()
    output_root = Path(output_root).resolve() if output_root else root
    require(not any((output_root / p).exists() for p in OUTPUTS), "Refusing to overwrite classical outputs")
    start = time.perf_counter()
    sp.validate_plan((root / "specs/plan.md").read_text())
    approved = json.loads((root / sp.OUTPUTS[0]).read_text())
    for path, digest in approved["source_hashes"].items():
        require(fe.sha256(root / path) == digest, f"Approved source SHA mismatch: {path}")
    data = sp.load_design_data(root)
    result = evaluate_design(data)
    require([(r["fold_id"], r["target_start"], r["target_end"]) for r in result["rows"]]
            == [(r["fold_id"], r["target_start"], r["target_end"]) for r in approved["rows"]],
            "Approved fold/window order mismatch")
    result["source_hashes"] = {p: fe.sha256(root / p) for p in (
        fe.OUTPUT, fe.MANIFEST, sp.OUTPUTS[0], "src/evaluation/splits.py", "src/models/baselines.py",
        "src/models/classical.py", "src/features/build.py", "config/simulation.yaml", "docs/metadata/module-domain.md")}
    result["runtime_versions"] = {p: importlib.metadata.version(p) for p in (
        "statsmodels", "scipy", "numpy", "pandas", "pyarrow")}
    result["semantic_target_read_max_index"] = data.attrs["semantic_target_read_max_index"]
    result["pipeline_runtime_seconds"] = time.perf_counter() - start
    result["semantic_sha256"] = bs.fingerprint(semantic_view(result))
    payloads = (json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                render_report(result))
    for path, content in zip(OUTPUTS, payloads):
        dest = output_root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output-root", type=Path)
    args = parser.parse_args()
    result = run_pipeline(args.root, args.output_root)
    print(json.dumps({"E-207": result["E-207"], **result["counts"], "final_test": result["final_test"]}))
    if result["E-207"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
