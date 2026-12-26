"""Monitoring-only H28 extension. Never writes published forecasts or evaluations."""
import argparse
from bisect import bisect_right
from datetime import datetime, time, timedelta, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
import yaml

from scripts import run_monitoring_replay as original
from src.evaluation.splits import ANCHOR
from src.features import build as fe
from src.models import baselines as bs, ml
from src.monitoring.replay import Arrival, Forecast, replay

ASSIGNMENT = original.ASSIGNMENT
DIRECTORY = ASSIGNMENT / "reports/monitoring-extended"
NEW_ORIGINS = (1011, 1039)
ORIGINS = (955, 983, *NEW_ORIGINS)
LAST_INDEX = 1067
LABEL = "SYNTHETIC OFFLINE REPLAY"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, default=str, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def base_policy():
    return yaml.safe_load((ASSIGNMENT / "config/monitoring.yaml").read_text())


def check_recipe():
    frozen = json.loads((ASSIGNMENT / "reports/task207-recipe.json").read_text())
    protocol = frozen["protocols"]["28"]
    if (protocol["model_recipe"] != ml.recipe()
            or protocol["model_recipe_sha256"] != bs.fingerprint(ml.recipe())):
        raise ValueError("Frozen HistGB recipe mismatch")
    for name in ("src/models/ml.py", "src/features/build.py", "data/features/category-enrollment.parquet"):
        if digest(ASSIGNMENT / name) != frozen["source_hashes"][name]:
            raise ValueError(f"Frozen forecast source mismatch: {name}")
    return protocol["model_recipe_sha256"]


def forecast_input(origin, domain):
    """Read target values only for <=origin; future input contains calendar only."""
    scope = [("scenario_id", "=", "SIM_42_MAIN"), ("published_domain", "=", domain)]
    columns = [*fe.KEYS, "time_index", "event_known_at", *fe.FLAGS]
    history = pq.read_table(original.SERIES, columns=[*columns, fe.TARGET],
                            filters=[*scope, ("time_index", "<=", origin)]).to_pandas()
    future = pq.read_table(original.SERIES, columns=columns,
                           filters=[*scope, ("time_index", ">", origin),
                                    ("time_index", "<=", origin + 28)]).to_pandas()
    future[fe.TARGET] = float("nan")
    return pd.concat([history, future], ignore_index=True).sort_values("date").reset_index(drop=True)


def generate_forecasts(path):
    if path.exists():
        raise ValueError("Refusing to overwrite additional forecasts; choose a fresh directory")
    recipe_sha = check_recipe()
    runs = []
    for origin in NEW_ORIGINS:
        for domain in base_policy()["domains"]:
            result = ml.fit_history(forecast_input(origin, domain), origin=ANCHOR + pd.Timedelta(days=origin), horizon=28)
            if not result["ml_success"] or not result["fit_completed"]:
                raise ValueError(f"Fit failed without fallback: {origin}/{domain}: {result['error']}")
            if result["forecast"]["metadata"]["future_actuals_used"]:
                raise ValueError("Future actuals used")
            runs.append({"origin": origin, "series_id": domain, **result})
    write_json(path, {
        "label": LABEL, "use": "MONITORING_ONLY_NOT_PUBLISHED_EVALUATION_OR_API",
        "recipe_sha256": recipe_sha, "recipe": ml.recipe(),
        "data_version": digest(original.SERIES),
        "source_hashes": {p: digest(ASSIGNMENT / p) for p in (
            "src/models/ml.py", "src/features/build.py", "reports/task207-recipe.json")},
        "runtime_versions": {p: importlib.metadata.version(p) for p in (
            "numpy", "pandas", "pyarrow", "scikit-learn", "threadpoolctl")},
        "training_availability": "SOURCE_HISTORY_THROUGH_ORIGIN_EOD;MONITORING_DELIVERY_IS_A_SEPARATE_CHANNEL",
        "runs": runs,
    })


def load_additional(path, policy):
    saved = json.loads(path.read_text())
    if (saved["recipe_sha256"] != check_recipe() or saved["recipe"] != ml.recipe()
            or saved["data_version"] != digest(original.SERIES)):
        raise ValueError("Additional forecast recipe/data mismatch")
    for source, sha in saved["source_hashes"].items():
        if digest(ASSIGNMENT / source) != sha:
            raise ValueError(f"Additional forecast source mismatch: {source}")
    expected = {(o, d) for o in NEW_ORIGINS for d in policy["domains"]}
    if len(saved["runs"]) != len(expected) or {(r["origin"], r["series_id"]) for r in saved["runs"]} != expected:
        raise ValueError("Additional fit schedule mismatch")
    forecasts = []
    for run in saved["runs"]:
        origin, domain = run["origin"], run["series_id"]
        origin_date = (ANCHOR + pd.Timedelta(days=origin)).date()
        rows = run["forecast"]["rows"]
        if (not run["ml_success"] or not run["fit_completed"]
                or run["forecast"]["metadata"]["future_actuals_used"]
                or pd.Timestamp(run["training"]["training_date_max"]).date() > origin_date
                or len(rows) != 28 or {r["horizon_day"] for r in rows} != set(range(1, 29))):
            raise ValueError("Invalid chronological fit receipt")
        model_version = f"MONITORING_ONLY:{ml.VERSION}:{saved['recipe_sha256'][:12]}:H28:o{origin}:{run['training']['training_labels_sha256'][:12]}"
        for row in rows:
            if row["origin"] != origin or row["published_domain"] != domain or row["protocol"] != "H28":
                raise ValueError("Additional forecast key mismatch")
            forecasts.append(Forecast(
                row["scenario_id"], domain, "H28", origin_date, pd.Timestamp(row["date"]).date(),
                row["horizon_day"], model_version, saved["data_version"],
                f"monitoring-extended/H28/{origin}/{domain}",
                datetime.combine(origin_date, time.max, timezone.utc), row["prediction"],
            ))
    return forecasts


def make_arrivals(records, policy):
    arrivals = []
    for row in records:
        day = row["time_index"] - policy["first_monitor_index"] + 1
        delay = policy["arrival_delay_days"] + (policy["extra_late_days"] if day % policy["late_every_nth_day"] == 0 else 0)
        target = row["date"].date()
        arrivals.append(Arrival(row["scenario_id"], row["published_domain"], target, 1,
                                datetime.combine(target + timedelta(days=delay), time(9), timezone.utc),
                                int(row[fe.TARGET])))
    return arrivals


def distribution_rows(reference, current, policy, domain, watermark):
    edges = policy["drift_bin_edges"]
    labels = ["[0, 1)", "[1, 20)", "[20, 40)", "[40, 80)", "[80, 160)", "[160, +inf)"]
    counts = [[0] * (len(edges) + 1) for _ in range(2)]
    for values, bins in zip((reference, current), counts):
        for value in values:
            bins[bisect_right(edges, value)] += 1
    import math
    rows = []
    for i, label in enumerate(labels):
        prior = (counts[0][i] + .5) / (len(reference) + .5 * len(labels))
        now = (counts[1][i] + .5) / (len(current) + .5 * len(labels))
        rows.append({"series_id": domain, "watermark": watermark, "bin_index": i, "bin": label,
                     "reference_count": counts[0][i], "current_count": counts[1][i],
                     "reference_n": len(reference), "current_n": len(current),
                     "reference_proportion": prior, "current_proportion": now,
                     "psi_contribution": (now - prior) * math.log(now / prior)
                     if min(len(reference), len(current)) >= policy["min_drift_samples"] else None})
    return rows


def build_report(directory=DIRECTORY):
    policy = base_policy()
    baseline = original.build_report(policy)  # Checks every frozen diagnostic point and reference.
    path = directory / "additional_forecasts.json"
    forecasts = original.load_forecasts(policy, policy["origins"]) + load_additional(path, policy)
    policy = {**policy, "origins": list(ORIGINS), "last_monitor_index": LAST_INDEX}
    records = pq.read_table(original.SERIES, columns=["scenario_id", "published_domain", "date", "time_index", fe.TARGET],
                            filters=[("scenario_id", "=", "SIM_42_MAIN"),
                                     ("time_index", ">=", policy["drift_reference_first_index"]),
                                     ("time_index", "<=", LAST_INDEX)]).to_pylist()
    reference = {("SIM_42_MAIN", d, "H28"): r for d, r in baseline["reference"].items()}
    drift_reference = {key: [r[fe.TARGET] for r in records if r["published_domain"] == key[1]
                             and r["time_index"] <= policy["drift_reference_last_index"]] for key in reference}
    arrivals = make_arrivals([r for r in records if r["time_index"] >= policy["first_monitor_index"]], policy)
    expected = {(d, i) for d in policy["domains"] for i in range(956, LAST_INDEX + 1)}
    actual_keys = {(a.series_id, (a.target_date - ANCHOR.date()).days) for a in arrivals}
    forecast_keys = {(f.series_id, (f.target_date - ANCHOR.date()).days) for f in forecasts}
    if len(forecasts) != len(expected) or len(arrivals) != len(expected) or actual_keys != expected or forecast_keys != expected:
        raise ValueError("Forecast-observation schedule is incomplete or duplicated")
    start, end = min(f.target_date for f in forecasts), max(a.arrived_at.date() for a in arrivals)
    watermarks = [datetime.combine(start + timedelta(days=i), time(23, 59), timezone.utc)
                  for i in range((end - start).days + 1)]
    result = replay(forecasts, arrivals, reference, drift_reference, policy, watermarks)
    for row in result["windows"]:
        row["data_drift_status"] = ("INSUFFICIENT_SAMPLES" if row["psi"] is None else
                                     "DRIFT_DETECTED" if row["psi"] > policy["drift_psi_threshold"] else "NO_DRIFT_DETECTED")
        eligible = [row["breaches"][m] for m in ("mae", "mape")]
        row["performance_status"] = ("THRESHOLD_BREACH" if any(m["breach"] for m in eligible)
                                      else "NO_THRESHOLD_BREACH" if any(m["eligible"] for m in eligible)
                                      else "INSUFFICIENT_PAIRS")
        row["drift_window_start"] = row["window_end"] - timedelta(days=111) if row["window_end"] else None
        row["label"] = LABEL
    for alert in result["alerts"]:
        drift = alert["metric"] == "psi"
        alert["alert_type"] = "DATA_DRIFT" if drift else "FORECAST_PERFORMANCE"
        alert["recommended_review"] = ("Review arrival completeness, input quality, seasonality and enrollment distribution; PSI alone does not authorize retraining."
                                          if drift else "Review matched forecasts, counts and affected dates; consider retraining only after a separate review decision.")
        if drift:
            alert["action"] = "REVIEW_DATA_DRIFT_NO_AUTOMATIC_RETRAIN"
        alert["automatic_retraining"] = False
    distribution = []
    for domain in policy["domains"]:
        distribution.extend(distribution_rows(drift_reference[("SIM_42_MAIN", domain, "H28")],
                            [a.actual for a in arrivals if a.series_id == domain], policy, domain, watermarks[-1]))
    return {
        "label": "SIMULATED REPLAY", "display_label": LABEL, "extension_version": "monitoring-extended-v1",
        "policy": policy, "reference": baseline["reference"], "reference_split": "diagnostic",
        "reference_source": baseline["reference_source"],
        "inputs": {**baseline["inputs"], str(path.relative_to(ASSIGNMENT.parent)): digest(path),
                   "assignment/config/monitoring.yaml": digest(ASSIGNMENT / "config/monitoring.yaml"),
                   "assignment/reports/monitoring-replay.json": digest(ASSIGNMENT / "reports/monitoring-replay.json")},
        "coverage": {"target_start": start, "target_end": max(f.target_date for f in forecasts),
                     "target_days_per_category": 112, "reference_start": (ANCHOR + pd.Timedelta(days=844)).date(),
                     "reference_end": (ANCHOR + pd.Timedelta(days=955)).date(),
                     "replay_first_watermark": watermarks[0], "replay_final_watermark": watermarks[-1]},
        "distribution": distribution, **result,
    }


def export_data(report, directory):
    write_json(directory / "monitoring_report.json", report)
    write_json(directory / "monitoring_alerts.json", report["alerts"])
    rows = []
    for row in report["windows"]:
        rows.append({k: v for k, v in row.items() if k not in ("breaches", "model_versions")})
        rows[-1].update({f"{m}_{k}": v for m, reading in row["breaches"].items() for k, v in reading.items()})
    frame = pd.DataFrame(rows)
    frame.to_csv(directory / "monitoring_extended.csv", index=False)
    frame[["series_id", "watermark", "drift_window_start", "window_end", "psi", "psi_reference_n", "psi_current_n", "data_drift_status", "label"]].to_csv(directory / "psi_results.csv", index=False)
    pd.DataFrame(report["distribution"]).to_csv(directory / "psi_distribution_comparison.csv", index=False)
    pairs = []
    for pair in report["pairs"]:
        forecast, actual = pair["forecast"], pair["actual"]
        pairs.append({**forecast, "actual": actual["actual"], "actual_version": actual["actual_version"],
                      "arrived_at": actual["arrived_at"], "error": pair["error"],
                      "forecast_source": "PUBLISHED_SNAPSHOT" if pd.Timestamp(forecast["as_of"]).date() < (ANCHOR + pd.Timedelta(days=1011)).date() else "MONITORING_ONLY_EXTENSION"})
    pd.DataFrame(pairs).to_csv(directory / "extended_forecast_pairs.csv", index=False)
    summary = {"label": LABEL, "coverage": report["coverage"], "policy": report["policy"],
               "reference": report["reference"], "pairs": len(pairs), "watermarks_per_category": len(report["windows"]) // 2,
               "alerts_total": len(report["alerts"]), "automatic_retraining": False,
               "categories": {}}
    for domain in report["policy"]["domains"]:
        windows = [r for r in report["windows"] if r["series_id"] == domain]
        available = [r for r in windows if r["psi"] is not None]
        observations = [r for r in pairs if r["series_id"] == domain]
        def descriptive_metrics(items):
            errors = [abs(r["error"]) for r in items]
            relative = [abs(r["error"]) / r["actual"] for r in items if r["actual"] > 0]
            return {"n_pairs": len(items), "n_positive": len(relative),
                    "mae": sum(errors) / len(errors) if errors else None,
                    "mape_pct": 100 * sum(relative) / len(relative) if relative else None}
        summary["categories"][domain] = {"final": windows[-1], "first_available_psi": available[0] if available else None,
                                         "psi_available_watermarks": len(available),
                                         "overall_monitoring_metrics": descriptive_metrics(observations),
                                         "scheduled_windows": [{"as_of": origin, **descriptive_metrics([r for r in observations if r["as_of"] == origin])}
                                                               for origin in sorted({r["as_of"] for r in observations})],
                                         "alerts": [a for a in report["alerts"] if a["series_id"] == domain]}
    write_json(directory / "monitoring_summary.json", summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DIRECTORY)
    parser.add_argument("--generate-forecasts", action="store_true", help="Exactly four new scheduled fits; no original evaluation rerun")
    args = parser.parse_args()
    args.output_dir = args.output_dir.resolve()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.generate_forecasts:
        generate_forecasts(args.output_dir / "additional_forecasts.json")
    report = build_report(args.output_dir)
    export_data(report, args.output_dir)
    print(f"{LABEL}: {len(report['pairs'])} pairs, {len(report['windows'])} readings, {len(report['alerts'])} review alerts")


if __name__ == "__main__":
    main()
