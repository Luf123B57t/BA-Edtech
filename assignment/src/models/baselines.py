"""TASK-203 category baselines. No fitting, outcome scoring or test unlock.

Only an observed prefix supplies predictions. Calendar/event effects and latent
diagnostics are unused; their future publication is irrelevant to these models.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.evaluation import splits as sp
from src.features import build as fe

VERSION = "TASK203-category-baselines-v1"
MODELS = ("naive", "seasonal_naive_7")
OUTPUT = "reports/baselines.md"
SCHEMA = {"scenario_id": "string", "published_domain": "string", "model": "string",
          "origin": "int64", "origin_date": "datetime64[ns]",
          "as_of_utc": "datetime64[ns, UTC]", "horizon": "int64",
          "horizon_day": "int64", "date": "datetime64[ns]", "prediction": "int64"}


class BaselineError(ValueError):
    """Invalid history or access; never silently impute."""


def require(condition, message):
    if not condition:
        raise BaselineError(message)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def _history(history, origin, model):
    require(model in MODELS, "Unknown baseline")
    require(set([*fe.KEYS, fe.TARGET]).issubset(history), "Missing history columns")
    require(isinstance(origin, pd.Timestamp) and origin.tz is None
            and origin == origin.normalize(), "Origin must be a naive midnight Timestamp")
    # Inspect scope/calendar metadata, but never convert future target values.
    require(not history[fe.KEYS].isna().any().any(), "Null history key")
    require(history.scenario_id.nunique() == 1 and history.scenario_id.iloc[0] == "SIM_42_MAIN",
            "Mixed/unsupported scenario")
    require(history.published_domain.nunique() == 1
            and history.published_domain.iloc[0] in fe.MEMBERS, "Mixed/unknown category")
    require(pd.api.types.is_datetime64_ns_dtype(history.date.dtype)
            and history.date.dt.tz is None and history.date.eq(history.date.dt.normalize()).all(),
            "Invalid daily date dtype")
    prefix = history.loc[history.date.le(origin), [*fe.KEYS, fe.TARGET]].sort_values("date").copy()
    require(not prefix.empty, "Missing history at origin")
    require(not prefix.duplicated(fe.KEYS).any(), "Duplicate history key")
    require(prefix.date.iloc[-1] == origin, "Missing origin observation")
    require(prefix.date.tolist() == list(pd.date_range(prefix.date.iloc[0], origin)),
            "History gap; no filling")
    require(len(prefix) >= (7 if model == "seasonal_naive_7" else 1), "Insufficient history")
    require(not prefix[fe.TARGET].map(lambda x: isinstance(x, (bool, np.bool_))).any(),
            "Boolean target is not a count")
    values = pd.to_numeric(prefix[fe.TARGET], errors="coerce").to_numpy(dtype=float)
    require(np.isfinite(values).all() and (values >= 0).all()
            and (values == np.floor(values)).all() and (values <= 2**53 - 1).all(),
            "Missing/nonfinite/negative/noninteger target")
    return prefix, values.astype(np.int64)


def forecast_history(history, *, origin, horizon, model):
    """Single series API; a contiguous prefix may begin at any daily date.

    Short-history boundary: Naive needs one observation; seasonal Naive needs
    seven. Future targets may be absent or poisoned without changing output.
    """
    require(type(horizon) is int and 1 <= horizon <= 56, "Horizon must be integer 1..56")
    prefix, values = _history(history, origin, model)
    if model == "naive":
        predictions = np.repeat(values[-1], horizon)
    else:
        predictions = values[-7:][np.arange(horizon) % 7]
    output = pd.DataFrame({
        "scenario_id": prefix.scenario_id.iloc[0],
        "published_domain": prefix.published_domain.iloc[0], "model": model,
        "origin": int((origin - sp.ANCHOR).days), "origin_date": origin,
        "as_of_utc": fe.end_of_day(origin), "horizon": horizon,
        "horizon_day": np.arange(1, horizon + 1, dtype=np.int64),
        "date": pd.date_range(origin + pd.Timedelta(days=1), periods=horizon),
        "prediction": predictions})
    output = output.astype(SCHEMA)
    output.attrs = {"version": VERSION, "provenance": "DERIVED_FROM_SYNTHETIC_HISTORY",
                    "history_rows": len(prefix), "history_max_actual_date": origin.isoformat(),
                    "future_actuals_used": False, "calendar_event_features_used": False}
    return output


def fold_history(data, fold):
    """TASK-202 geometry; test prefixes remain locked even with external receipts."""
    fold.validate()
    require(fold.stage != "test", "FINAL_TEST_LOCKED")
    require({*fe.KEYS, fe.TARGET, "time_index"}.issubset(data), "Missing fold columns")
    require(data.scenario_id.eq(fold.scenario_id).all(), "Cross-scenario input")
    # Isolate scope before any target validation or use.
    prefix = data.loc[data.published_domain.eq(fold.category)
                      & data.time_index.le(fold.origin)].copy()
    require(len(prefix) > 0, "Missing category history")
    require(prefix.time_index.dtype.kind in "iu" and prefix.time_index.ge(0).all(), "Invalid time index")
    require(prefix.date.eq(sp.ANCHOR + pd.to_timedelta(prefix.time_index, unit="D")).all(),
            "Date/index conflict")
    require(prefix.time_index.min() == 0, "Incomplete scenario prefix")
    return prefix


def forecast_fold(data, fold, model):
    return forecast_history(fold_history(data, fold), origin=sp.index_day(fold.origin),
                            horizon=fold.horizon, model=model)


def serialize_forecast(frame):
    """Stable transport including full dtype schema and model provenance."""
    records = json.loads(frame.to_json(orient="records", date_format="iso", date_unit="ns"))
    return {"schema": {c: str(t) for c, t in frame.dtypes.items()},
            "metadata": frame.attrs, "rows": records}


def evaluate_design(data):
    """Run tuning predictions only; other stages report prefix eligibility.

    No call to outcome_labels or ledger phase transitions; no labels scored.
    Calibration/diagnostic training prefixes can be validated without granting
    access to their outcome windows. Final-test prefixes are never touched.
    """
    rows, forecasts = [], []
    for fold in sp.folds():
        for model in MODELS:
            row = {"fold_id": fold.fold_id, "stage": fold.stage, "horizon": fold.horizon,
                   "origin": fold.origin, "category": fold.category, "model": model,
                   "target_start": fold.origin + 1, "target_end": fold.origin + fold.horizon,
                   "status": "NOT_SCORED_LOCKED_OR_DEFERRED", "prefix_eligible": None,
                   "history_rows": None, "reason": "FINAL_TEST_LOCKED"}
            if fold.stage != "test":
                try:
                    prefix, _ = _history(fold_history(data, fold), sp.index_day(fold.origin), model)
                    row.update(prefix_eligible=True, history_rows=len(prefix), reason="")
                    if fold.stage == "tuning":
                        transport = serialize_forecast(forecast_fold(data, fold, model))
                        row.update(status="FORECAST_ONLY_TUNING_NOT_SCORED",
                                   forecast_sha256=fingerprint(transport))
                        forecasts.append({"fold_id": fold.fold_id, "model": model, **transport})
                except BaselineError as error:
                    row.update(prefix_eligible=False, status="INELIGIBLE_NO_IMPUTATION", reason=str(error))
            rows.append(row)
    return {"version": VERSION, "rows": rows, "forecasts": forecasts,
            "final_test": "LOCKED", "outcome_reads": 0,
            "scoring": "NOT_RUN_OPTIONAL_TUNING_SCORING", "observed": "NOT_RUN_OPTIONAL",
            "calendar_event_features_used": False, "schema": SCHEMA}


def render_report(result):
    eligible = sum(r["prefix_eligible"] is True for r in result["rows"])
    ineligible = sum(r["prefix_eligible"] is False for r in result["rows"])
    locked = sum(r["prefix_eligible"] is None for r in result["rows"])
    lines = ["# TASK-203 — Forecasting baselines", "",
             "Naive: yhat(o+h)=y(o). Seasonal Naive lag-7: yhat(o+h)=y(o-6+((h-1) mod 7)).",
             "H28/H56 repeat observed last value/week at the original origin; no future actuals, fitting or event features.",
             "2 published-domain aggregate series; target category_enrollments, registrations/category/day. SYNTHETIC inputs; predictions DERIVED_FROM_SYNTHETIC_HISTORY.",
             f"78 fixed fold/category rows ×2 baselines =156 metadata rows: {eligible} eligible prefixes, {ineligible} ineligible, {locked} test-locked/unverified prefixes.",
             f"Tuning-only: {len(result['forecasts'])} forecast paths / {sum(len(f['rows']) for f in result['forecasts'])} predictions; no actual outcome arrays saved.",
             "All non-tuning stages: NOT_SCORED_LOCKED_OR_DEFERRED, metadata/eligibility only; final-test prefixes and targets never read.",
             "Tuning scoring NOT_RUN_OPTIONAL_TUNING_SCORING; no MAE/RMSE/MAPE, selection or superiority claim. No ledger unlock/freeze/calibration receipts.",
             "Baselines need 1/7 contiguous observations; all prefix counts include days0..origin. TASK-201 feature cold-start28 exclusion does not apply to these feature-free baselines.",
             "Missing/null/negative/fractional/duplicate/gap/cross-scenario histories fail; never impute zero. Unknown schedules are unused, not predictive inputs.",
             "Observed-relative diagnostic NOT_RUN_OPTIONAL: no additional W/mask/maturity baseline evaluation; 45 undated remain upstream quarantine.",
             "39 origin/protocol IDs are not independent replications. Classical/ML/common-metric comparison E-209..E-212 remains TASK-204..206; NFR-009 model-level remains DEFERRED beyond these baseline-specific invariance tests.",
             "H28 K18/H56 K7,n_effective UNKNOWN,CALIBRATION_ELIGIBILITY NOT_ESTABLISHED; no intervals/coverage/external validity claim.",
             "Q-004 rubric/submission PENDING; Q-011 ASSUMED; cloud/publication DEFERRED. TASK-204+ NOT_RUN.", "",
             "## Output schema and deterministic manifest", "", "```json",
             json.dumps({k: v for k, v in result.items() if k not in ("rows", "forecasts")},
                        ensure_ascii=False, sort_keys=True, indent=2), "```", "",
             "Transport has typed rows + schema + metadata (version,history_rows,history_max_actual_date,future_actuals_used=false,calendar_event_features_used=false). Same-runtime deterministic JSON/SHA-256; no clock/random seed required.",
             "", "## Fixed fold / baseline evidence", "",
             "| Fold ID | Model | Target indices | History rows | Prefix eligible | Status / reason | Forecast transport SHA-256 |",
             "|---|---|---|---|---|---|---|"]
    for r in result["rows"]:
        lines.append(f"| {r['fold_id']} | {r['model']} | {r['target_start']}..{r['target_end']} | {r['history_rows']} | {r['prefix_eligible']} | {r['status']} {r['reason']} | {r.get('forecast_sha256', '')} |")
    return "\n".join(lines) + "\n"


def run_pipeline(root, output_root=None):
    root = Path(root).resolve()
    destination = (Path(output_root).resolve() if output_root else root) / OUTPUT
    require(not destination.exists(), "Refusing to overwrite existing baseline report")
    sp.validate_plan((root / "specs/plan.md").read_text())
    approved = json.loads((root / sp.OUTPUTS[0]).read_text())
    require(approved["fold_count"] == 78, "Backtest manifest geometry conflict")
    for path, digest in approved["source_hashes"].items():
        require(fe.sha256(root / path) == digest, f"Approved source SHA mismatch: {path}")
    data = sp.load_design_data(root)
    result = evaluate_design(data)
    result["source_hashes"] = {p: fe.sha256(root / p) for p in (
        fe.OUTPUT, fe.MANIFEST, sp.OUTPUTS[0], "src/evaluation/splits.py", "src/models/baselines.py")}
    result["runtime"] = {p: importlib.metadata.version(p) for p in ("numpy", "pandas", "pyarrow")}
    result["semantic_target_read_max_index"] = data.attrs["semantic_target_read_max_index"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(render_report(result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output-root", type=Path)
    args = parser.parse_args()
    result = run_pipeline(args.root, args.output_root)
    print(json.dumps({"fold_model_rows": len(result["rows"]), "forecast_paths": len(result["forecasts"]),
                      "final_test": result["final_test"], "outcome_reads": result["outcome_reads"]}))


if __name__ == "__main__":
    main()
