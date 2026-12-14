"""Build a monitoring report from immutable release forecasts and simulated arrivals."""

import argparse
import hashlib
import json
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from math import isfinite
from statistics import mean
from zipfile import ZipFile

import pyarrow.parquet as pq
import yaml

from src.evaluation.splits import ANCHOR, PROTOCOLS
from src.monitoring.replay import Arrival, Forecast, replay

ASSIGNMENT = Path(__file__).resolve().parents[1]
RESPONSE_ZIP = ASSIGNMENT.parent / "data/responses.zip"
SERIES = ASSIGNMENT / "data/features/category-enrollment.parquet"
VALIDATION_EVIDENCE = ASSIGNMENT / "reports/task207-closure/intervals-chronological.json"
SERIES_PATH = SERIES.relative_to(ASSIGNMENT.parent).as_posix()


def validation_reference(policy, scenario, evidence, forecasts, records):
    horizon = policy["forecast_days"]
    domains = policy["domains"]
    origins = policy["validation_origins"]
    expected = {(domain, origin, step) for domain in domains for origin in origins
                for step in range(1, horizon + 1)}
    snapshot = {(f.series_id, (f.as_of - ANCHOR.date()).days, f.horizon_day): f
                for f in forecasts}
    actuals = {(row["published_domain"], row["time_index"]): row["category_enrollments"]
               for row in records}
    if (len(snapshot) != len(forecasts) or snapshot.keys() != expected
            or len(actuals) != len(records) or evidence["selection"]["model"] != policy["validation_model"]):
        raise ValueError("Validation forecasts or evidence do not match the declared keys or model")
    validated = {}
    for row in evidence["diagnostic_intervals"]:
        protocol, domain, unit, step_text = row["scope"].split(":")
        if protocol != policy["protocol"] or domain not in domains or unit != "daily":
            continue
        origin, step = row["origin"], int(step_text)
        key = domain, origin, step
        if key not in expected or key in validated or row["horizon"] != horizon:
            raise ValueError(f"Unexpected or duplicate validation key: {key}")
        point, actual = row["point"], row["actual"]
        if (not isfinite(point) or not isfinite(actual) or point < 0 or actual < 0
                or point != snapshot[key].predicted or actual != actuals.get((domain, origin + step))):
            raise ValueError(f"Validation row does not match archived forecast and actual: {key}")
        validated[key] = (abs(point - actual), actual)
    if validated.keys() != expected:
        raise ValueError("Incomplete validation keys")

    reference = {}
    for domain in domains:
        keys = [(domain, origin, step) for origin in origins for step in range(1, horizon + 1)]
        pairs = [validated[key] for key in keys]
        positive = [error / actual for error, actual in pairs if actual > 0]
        versions = {str(origin): sorted({snapshot[key].model_version for key in keys if key[1] == origin})
                    for origin in origins}
        if any(len(items) != 1 for items in versions.values()):
            raise ValueError(f"Mixed validation model versions: {domain}")
        reference[scenario, domain, policy["protocol"]] = {
            "mae": mean(error for error, _ in pairs),
            "mape_pct": 100 * mean(positive) if positive else None,
            "n_pairs": len(pairs), "n_positive": len(positive), "n_zero": len(pairs) - len(positive),
            "mape_coverage": len(positive) / len(pairs),
            "origins": origins, "model_versions": {origin: items[0] for origin, items in versions.items()},
        }
    return reference


def load_forecasts(policy, origins):
    forecasts = []
    with ZipFile(RESPONSE_ZIP) as archive:
        for origin in origins:
            for domain in policy["domains"]:
                member = f"{policy['protocol']}/{origin}/{domain}/{policy['forecast_days']}.json"
                payload = json.loads(archive.read(member))
                if (
                    payload["grouping"]["code"] != domain or payload["protocol"] != policy["protocol"]
                    or payload["horizon_days"] != policy["forecast_days"]
                    or len(payload["predictions"]) != policy["forecast_days"]
                ):
                    raise ValueError(f"Forecast does not match the declared schedule: {member}")
                saved_at = datetime.fromisoformat(payload["as_of"])
                for prediction in payload["predictions"]:
                    forecasts.append(Forecast(
                        scenario_id=payload["scenario_id"], series_id=domain,
                        protocol=payload["protocol"], as_of=saved_at.date(),
                        target_date=date.fromisoformat(prediction["date"]),
                        horizon_day=prediction["horizon_day"],
                        model_version=payload["model_version"], data_version=payload["data_version"],
                        prediction_version=member, saved_at=saved_at, predicted=prediction["point"],
                    ))
    return forecasts


def build_report(policy):
    # Plan and fix the forecast schedule before loading any replay targets.
    horizon = policy["forecast_days"]
    protocol = PROTOCOLS.get(horizon)
    origins = policy["validation_origins"]
    if (protocol is None or policy["protocol"] != f"H{horizon}"
            or sorted(origins) != list(protocol.diagnostic)):
        raise ValueError("Validation origins must match the frozen diagnostic split")
    if sorted(policy["origins"]) != list(protocol.test):
        raise ValueError("Replay origins must match the frozen final-test schedule")
    forecasts = load_forecasts(policy, policy["origins"])
    validation_forecasts = load_forecasts(policy, origins)
    scenario_ids = {f.scenario_id for f in forecasts}
    if len(scenario_ids) != 1:
        raise ValueError("Expected one synthetic scenario")
    scenario = next(iter(scenario_ids))
    input_hashes = {
        p.relative_to(ASSIGNMENT.parent).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (SERIES, RESPONSE_ZIP, VALIDATION_EVIDENCE)
    }
    series_digest = input_hashes[SERIES_PATH]
    evidence = json.loads(VALIDATION_EVIDENCE.read_text())
    if ({f.data_version for f in (*forecasts, *validation_forecasts)} != {series_digest}
            or {f.scenario_id for f in validation_forecasts} != {scenario}
            or evidence["source_hashes"].get(SERIES.relative_to(ASSIGNMENT).as_posix()) != series_digest):
        raise ValueError("Forecast and evidence versions must match the replay input series")
    validation_records = pq.read_table(
        SERIES, columns=["published_domain", "time_index", "category_enrollments"],
        filters=[("scenario_id", "=", scenario), ("time_index", ">", min(origins)),
                 ("time_index", "<=", max(origins) + horizon), ("published_domain", "in", policy["domains"])],
    ).to_pylist()
    reference = validation_reference(policy, scenario, evidence, validation_forecasts, validation_records)
    first_index, last_index = policy["first_monitor_index"], policy["last_monitor_index"]
    baseline_first, baseline_last = policy["drift_reference_first_index"], policy["drift_reference_last_index"]
    records = pq.read_table(
        SERIES, columns=["scenario_id", "published_domain", "date", "time_index", "category_enrollments"],
        filters=[("scenario_id", "=", scenario), ("time_index", ">=", baseline_first),
                 ("time_index", "<=", last_index), ("published_domain", "in", policy["domains"])],
    ).to_pylist()
    drift_ref = {key: [] for key in reference}
    arrivals = []
    for row in records:
        index, domain = row["time_index"], row["published_domain"]
        if baseline_first <= index <= baseline_last:
            drift_ref[(scenario, domain, policy["protocol"])].append(row["category_enrollments"])
        if first_index <= index <= last_index:
            target = row["date"].date()
            delay = policy["arrival_delay_days"]
            if (index - first_index + 1) % policy["late_every_nth_day"] == 0:
                delay += policy["extra_late_days"]
            arrives = datetime.combine(target + timedelta(days=delay), time(hour=9), timezone.utc)
            arrivals.append(Arrival(scenario, domain, target, 1, arrives, row["category_enrollments"]))
    arrival_keys = {arrival.key for arrival in arrivals}
    if arrival_keys != {forecast.actual_key for forecast in forecasts}:
        raise ValueError("Replay actual keys do not match the fixed forecast schedule")
    start = min(f.target_date for f in forecasts)
    end = max(a.arrived_at.date() for a in arrivals)
    watermarks = [
        datetime.combine(start + timedelta(days=offset), time(hour=23, minute=59), timezone.utc)
        for offset in range((end - start).days + 1)
    ]
    result = replay(forecasts, arrivals, reference, drift_ref, policy, watermarks)
    return {
        "label": policy["label"], "policy": policy,
        "inputs": input_hashes,
        "reference_source": VALIDATION_EVIDENCE.relative_to(ASSIGNMENT.parent).as_posix(),
        "reference_split": "diagnostic",
        "reference": {key[1]: values for key, values in reference.items()},
        **result,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    policy = yaml.safe_load((ASSIGNMENT / "config/monitoring.yaml").read_text())
    result = build_report(policy)
    args.output.write_text(json.dumps(result, default=str, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    print(f"{result['label']}: {len(result['pairs'])} pairs, {len(result['windows'])} windows, "
          f"{len(result['alerts'])} review alerts")


if __name__ == "__main__":
    main()
