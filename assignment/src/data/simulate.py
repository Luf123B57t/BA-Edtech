"""TASK-103: frozen 2013 prior → labelled synthetic counts → 2014 sensitivity.

Không đọc raw student rows, không fit model forecasting hoặc tune từ 2014.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import platform
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from src.data.aggregate import COLUMNS, METADATA_KEY, TARGET
from src.data.audit import ContractError, sha256


DOMAINS = {"AAA": "Social Sciences", "BBB": "Social Sciences", "CCC": "STEM",
           "DDD": "STEM", "EEE": "STEM", "FFF": "STEM", "GGG": "Social Sciences"}
DOMAIN_SOURCE = "EXTERNAL_VERIFIED_PAPER_TABLE_1"
DOMAIN_VERSION = "OULAD_2017_TABLE_1"
EFFECTS = ("trend", "weekly", "semester_start", "semester_end", "holiday", "campaign", "noise")
DIAGNOSTICS = {"trend_factor", "weekday_factor", "semester_factor", "holiday_factor",
               "campaign_factor", "expected_rate", "noise_component"}
OUTPUT = "data/derived/synthetic-enrollment.parquet"


def canonical_hash(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def verify_observed(root: Path) -> tuple[pd.DataFrame, dict]:
    """Verify hash trước read; undated reconcile bằng metadata, không sum daily column."""
    path = root / "data/derived/observed-enrollment.parquet"
    manifest = (root / "reports/source-manifest.md").read_text()
    expected = re.search(r"SHA256=([0-9a-f]{64})", manifest)
    if expected is None or sha256(path) != expected.group(1):
        raise ContractError("TASK-102 Parquet SHA256 does not match source-manifest")
    table = pq.read_table(path)
    try:
        meta = json.loads(table.schema.metadata[METADATA_KEY])
    except (TypeError, KeyError, ValueError):
        raise ContractError("TASK-102 metadata missing/invalid") from None
    if (meta.get("contract_version") != "TASK102-v1" or meta.get("estimand") != TARGET
            or meta.get("time_basis") != "RELATIVE" or meta.get("true_enrollment_demand") != "UNKNOWN"
            or meta.get("provenance") != "DERIVED_FROM_OBSERVED" or not meta.get("coverage_assumption")
            or meta.get("zero_policy") != "A-009_ZERO_COMPLETE_ONLY_WITHIN_W_RUN"
            or set(meta.get("field_provenance", {})) != set(COLUMNS)):
        raise ContractError("TASK-102 estimand/time/zero/provenance contract mismatch")
    frame = table.to_pandas()
    if (list(frame.columns) != list(COLUMNS)
            or {column: str(frame[column].dtype) for column in frame} != COLUMNS
            or len(frame) != 5951 or int(frame[TARGET].sum()) != 32548
            or frame.duplicated(["code_module", "code_presentation", "relative_day"]).any()
            or not frame[TARGET].ge(0).all() or set(frame.code_module) != set(DOMAINS)):
        raise ContractError("TASK-102 schema/grain/count mismatch")
    if (not frame.missing_day_mask.equals(frame[TARGET].eq(0))
            or not frame.unknown_mask_signups.isna().equals(frame.missing_day_mask)
            or not frame.loc[~frame.missing_day_mask, "unknown_mask_signups"].astype("int64").equals(
                frame.loc[~frame.missing_day_mask, TARGET])):
        raise ContractError("TASK-102 zero/mask mismatch")
    quarantine = meta.get("undated_quarantine", [])
    qmap = {(r["code_module"], r["code_presentation"]): r["undated_count"] for r in quarantine}
    windows = {(r["code_module"], r["code_presentation"]): (r["window_start"], r["window_end"])
               for r in meta.get("observation_window", [])}
    if (len(qmap) != len(quarantine) or sum(qmap.values()) != 45
            or any(not isinstance(v, int) or v <= 0 for v in qmap.values()) or len(windows) != 22):
        raise ContractError("TASK-102 quarantine/window metadata mismatch")
    seen = set()
    for key, group in frame.groupby(["code_module", "code_presentation"], sort=True):
        seen.add(key)
        start, end = windows.get(key, (None, None))
        if (start is None or group.relative_day.tolist() != list(range(start, end + 1))
                or not group.observation_window_start.eq(start).all()
                or not group.observation_window_end.eq(end).all()
                or not group.undated_count.eq(qmap.get(key, 0)).all()):
            raise ContractError("TASK-102 run window/quarantine mismatch")
    if seen != set(windows) or not set(qmap) <= seen:
        raise ContractError("TASK-102 metadata run coverage mismatch")
    expected_sources = dict(re.findall(r"\| (archive/[^ |]+\.csv) \| ([0-9a-f]{64}) \|", manifest))
    if (meta.get("source_hashes") != expected_sources or len(expected_sources) != 2
            or any(sha256(root / name) != digest for name, digest in expected_sources.items())):
        raise ContractError("TASK-102 raw source hashes/manifest mismatch")
    return frame, {"observed_sha256": expected.group(1), "source_hashes": expected_sources,
                   "task102_manifest_sha256": sha256(root / "reports/source-manifest.md"),
                   "dated_count": 32548, "undated_count": sum(qmap.values())}


def load_settings(path: Path) -> dict:
    settings = json.loads(path.read_text())  # JSON là subset YAML1.2; không thêm dependency.
    base = {key: value for key, value in settings.items() if key != "frozen_calibration"}
    if (base["start_date"] != "2024-01-01" or base["end_date"] != "2026-12-31"
            or base["calendar_padding_days"] < 322 or base["scenario_group_enabled"]
            or base["noise_distribution"] != "Poisson"
            or len(base["weekday_weights_mon_sun"]) != 7
            or min(base["weekday_weights_mon_sun"]) <= 0
            or base["semester_duration_days"] <= 0
            or DIAGNOSTICS.intersection(base["feature_allowlist"])
            or "enrollments" in base["feature_allowlist"]):
        raise ContractError("unsupported simulation contract/settings")
    if pd.Timestamp(base["schedule_known_at"]) >= pd.Timestamp(base["start_date"], tz="UTC"):
        raise ContractError("scenario schedule must be known before exported history")
    return settings


def calibrate(train: pd.DataFrame) -> dict:
    """Chỉ nhận partition2013; volume=mean run totals, profile=count-weighted empirical PMF."""
    if train.empty or not train.code_presentation.str.startswith("2013").all():
        raise ContractError("calibration requires 2013-only data")
    support = np.arange(int(train.relative_day.min()), int(train.relative_day.max()) + 1)
    if max(abs(support[0]), abs(support[-1])) > 322:
        raise ContractError("calibration support exceeds declared padding")
    totals = train.groupby(["code_module", "code_presentation"])[TARGET].sum()
    if totals.le(0).any():
        raise ContractError("calibration run has no dated events")

    def fit(rows, volume, fallback):
        counts = rows.groupby("relative_day")[TARGET].sum().reindex(support, fill_value=0).to_numpy(float)
        return {"volume": float(volume), "profile": (counts / counts.sum()).tolist(),
                "fallback": fallback, "partition": "2013_only_pooled_fallback" if fallback else "2013_only",
                "training_runs": sorted(f"{m}/{p}" for m, p in rows.groupby(["code_module", "code_presentation"]).groups),
                "training_window_days": len(rows), "training_active_days": int(rows[TARGET].gt(0).sum()),
                "zero_policy_daily_rate": float(rows[TARGET].sum() / len(rows)),
                "unknown_mask_daily_rate": float(rows[TARGET].sum() / rows[TARGET].gt(0).sum())}

    parameters = {}
    for course in sorted(DOMAINS):
        rows = train.loc[train.code_module.eq(course)]
        fallback = rows.empty
        parameters[course] = fit(train if fallback else rows,
                                 totals.mean() if fallback else totals.loc[course].mean(), fallback)
    return {"support_start": int(support[0]), "support_end": int(support[-1]),
            "training_dated_total": int(train[TARGET].sum()), "training_run_count": len(totals),
            "parameters": parameters}


def freeze(root: Path, settings: dict, train: pd.DataFrame, sources: dict) -> dict:
    base = {key: value for key, value in settings.items() if key != "frozen_calibration"}
    fit = calibrate(train)
    payload = {"calibration": fit, "assumptions_sha256": canonical_hash(base), "sources": sources}
    fingerprint = canonical_hash(payload)
    existing = settings.get("frozen_calibration")
    if existing:
        if (existing.get("payload") != payload or existing.get("sha256") != fingerprint):
            raise ContractError("frozen config differs; no retune/reset after 2014 sensitivity")
        return existing
    record = {"payload": payload, "sha256": fingerprint, "frozen_at": utc_now(),
              "creator_role": "AI implementation authorized by user, not student-authorship claim",
              "prior_2014_exposure": "descriptive audit2026-11-16 and TASK-102; not a blinded holdout"}
    settings["frozen_calibration"] = record
    path = root / "config/simulation.yaml"
    if path.resolve() != path:
        raise ContractError("config path must not traverse symlinks")
    path.write_text(json.dumps(settings, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    if load_settings(path)["frozen_calibration"] != record:
        raise ContractError("freeze persistence verification failed")
    return record


def enrich_domains(frame: pd.DataFrame, mapping: pd.DataFrame | None = None) -> pd.DataFrame:
    if mapping is None:
        mapping = pd.DataFrame(sorted(DOMAINS.items()), columns=["course_code", "published_domain"])
    if (list(mapping.columns) != ["course_code", "published_domain"] or mapping.course_code.duplicated().any()
            or dict(zip(mapping.course_code, mapping.published_domain)) != DOMAINS
            or not set(frame.course_code) <= set(DOMAINS)):
        raise ContractError("published-domain mapping must be unique and match Table1 7/7")
    result = frame.merge(mapping, on="course_code", how="left", validate="many_to_one", sort=False)
    if len(result) != len(frame) or result.published_domain.isna().any():
        raise ContractError("domain enrichment changed rows or lost keys")
    result["published_domain_source"] = DOMAIN_SOURCE
    result["module_domain_mapping_version"] = DOMAIN_VERSION
    return result


def cohort_starts(settings: dict, padding: int | None = None) -> list[pd.Timestamp]:
    padding = settings["calendar_padding_days"] if padding is None else padding
    low = pd.Timestamp(settings["start_date"]) - pd.Timedelta(days=padding)
    high = pd.Timestamp(settings["end_date"]) + pd.Timedelta(days=padding)
    return [date for year in range(low.year, high.year + 1) for md in settings["term_start_month_days"]
            if low <= (date := pd.Timestamp(f"{year}-{md}")) <= high]


def factors(dates: pd.DatetimeIndex, settings: dict, disabled: str | None = None,
            strength: float = 1.0) -> dict[str, np.ndarray]:
    start_flag = np.zeros(len(dates), dtype=bool)
    end_flag = np.zeros(len(dates), dtype=bool)
    campaign = np.zeros(len(dates), dtype=bool)
    for year in range(dates.min().year - 1, dates.max().year + 2):
        for md in settings["term_start_month_days"]:
            delta = (dates - pd.Timestamp(f"{year}-{md}")).days.to_numpy()
            lo, hi = settings["semester_start_window"]
            start_flag |= (delta >= lo) & (delta <= hi)
            lo, hi = settings["semester_end_window"]
            end_delta = delta - settings["semester_duration_days"]
            end_flag |= (end_delta >= lo) & (end_delta <= hi)
        for md in settings["campaign_month_days"]:
            delta = (dates - pd.Timestamp(f"{year}-{md}")).days.to_numpy()
            campaign |= (delta >= 0) & (delta < settings["campaign_duration_days"])
    holiday = np.isin(dates.strftime("%m-%d"), settings["holiday_month_days"])
    elapsed = (dates - pd.Timestamp(settings["start_date"])).days.to_numpy() / 365.25
    trend = np.clip(1 + settings["annual_trend_rate"] * strength * elapsed, *settings["trend_bounds"])
    weekday = np.asarray(settings["weekday_weights_mon_sun"], dtype=float)
    weekday = 1 + strength * (weekday / weekday.mean() - 1)
    values = {"trend": trend, "weekly": weekday[dates.dayofweek],
              "semester_start": np.where(start_flag, 1 + strength * (settings["semester_start_multiplier"] - 1), 1),
              "semester_end": np.where(end_flag, 1 + strength * (settings["semester_end_multiplier"] - 1), 1),
              "holiday": np.where(holiday, 1 + strength * (settings["holiday_multiplier"] - 1), 1),
              "campaign": np.where(campaign, 1 + strength * (settings["campaign_multiplier"] - 1), 1)}
    if disabled in values:
        values[disabled] = np.ones(len(dates))
    if any(not np.isfinite(value).all() or (value <= 0).any() for value in values.values()):
        raise ContractError("nonpositive/nonfinite effect factor")
    return {**values, "semester_start_flag": start_flag, "semester_end_flag": end_flag,
            "holiday_flag": holiday, "campaign_flag": campaign}


def generate(settings: dict, calibration: dict, *, seed: int | None = None,
             disabled: str | None = None, strength: float = 1.0,
             starts: list[pd.Timestamp] | None = None) -> tuple[pd.DataFrame, list[dict]]:
    seed = settings["seed"] if seed is None else seed
    if disabled is not None and disabled not in EFFECTS:
        raise ContractError("unknown ablation effect")
    dates = pd.date_range(settings["start_date"], settings["end_date"], freq="D")
    support = np.arange(calibration["support_start"], calibration["support_end"] + 1)
    starts = cohort_starts(settings) if starts is None else starts
    out_factors = factors(dates, settings, disabled, strength)
    frames, events = [], []
    for course_index, course in enumerate(sorted(DOMAINS)):
        prior = calibration["parameters"][course]
        profile = np.asarray(prior["profile"], dtype=float)
        if (len(profile) != len(support) or (profile < 0).any()
                or not np.isclose(profile.sum(), 1) or prior["volume"] <= 0):
            raise ContractError("invalid frozen profile/volume")
        rate = np.zeros(len(dates))
        for start in starts:
            full_dates = pd.DatetimeIndex(start + pd.to_timedelta(support, unit="D"))
            fx = factors(full_dates, settings, disabled, strength)
            seasonal = fx["weekly"] * fx["semester_start"] * fx["semester_end"] * fx["holiday"] * fx["campaign"]
            normalizer = float(np.sum(profile * seasonal))
            contribution = prior["volume"] * profile * seasonal * fx["trend"] / normalizer
            indices = (full_dates - dates[0]).days.to_numpy()
            inside = (indices >= 0) & (indices < len(dates))
            rate[indices[inside]] += contribution[inside]
            events.append({"course_code": course, "cohort_start": start.date().isoformat(),
                           "semester_end": (start + pd.Timedelta(days=settings["semester_duration_days"])).date().isoformat(),
                           "profile_start": full_dates[0].date().isoformat(), "profile_end": full_dates[-1].date().isoformat(),
                           "partial": not bool(inside.all()), "base_volume": prior["volume"],
                           "full_expected_volume": float(contribution.sum()),
                           "in_window_expected_volume": float(contribution[inside].sum()),
                           "seasonal_normalizer": normalizer, "known_at": settings["schedule_known_at"],
                           "provenance": "SYNTHETIC_CALENDAR_ASSUMED_NOT_HISTORICAL"})
        rng = np.random.default_rng(np.random.SeedSequence([seed, course_index]))
        counts = np.floor(rate + 0.5).astype("int64") if disabled == "noise" else rng.poisson(rate)
        scenario = f"SIM_{seed}_MAIN" if seed == settings["seed"] else f"SIM_{seed}_STRESS"
        frame = pd.DataFrame({"scenario_id": scenario, "series_id": f"{scenario}:{course}",
                              "course_code": course, "date": dates, "time_index": np.arange(len(dates)),
                              "enrollments": counts, "coverage_status": "COMPLETE", "scenario_group": None,
                              "event_known_at": pd.Timestamp(settings["schedule_known_at"]),
                              "provenance": "SYNTHETIC", "calibration_partition": prior["partition"],
                              "generator_version": settings["generator_version"], "seed": seed,
                              "trend_factor": out_factors["trend"], "weekday_factor": out_factors["weekly"],
                              "semester_factor": out_factors["semester_start"] * out_factors["semester_end"],
                              "holiday_factor": out_factors["holiday"], "campaign_factor": out_factors["campaign"],
                              "expected_rate": rate, "noise_component": counts - rate})
        for flag in ("semester_start_flag", "semester_end_flag", "holiday_flag", "campaign_flag"):
            frame[flag] = out_factors[flag]
        # Parquet stores ms/us/ns, so pin ns rather than allow second→ms coercion.
        frame["event_known_at"] = frame["event_known_at"].astype("datetime64[ns, UTC]")
        frames.append(frame)
    result = enrich_domains(pd.concat(frames, ignore_index=True))
    for column in result.select_dtypes(include="object").columns:
        result[column] = result[column].astype("string")
    return result, events


def sensitivity_2014(test: pd.DataFrame, calibration: dict) -> list[dict]:
    if test.empty or not test.code_presentation.str.startswith("2014").all():
        raise ContractError("sensitivity requires 2014-only data")
    support = np.arange(calibration["support_start"], calibration["support_end"] + 1)
    result = []
    for (course, run), rows in test.groupby(["code_module", "code_presentation"], sort=True):
        prior = calibration["parameters"][course]
        daily = rows.set_index("relative_day")[TARGET]
        actual_total = int(daily.sum())
        union = np.union1d(support, daily.index)
        p = pd.Series(prior["profile"], index=support).reindex(union, fill_value=0).to_numpy()
        q = daily.reindex(union, fill_value=0).to_numpy() / actual_total
        result.append({"course_code": course, "presentation": run, "fallback": prior["fallback"],
                       "known_signups": actual_total, "prior_volume": prior["volume"],
                       "volume_difference_fraction": actual_total / prior["volume"] - 1,
                       "profile_total_variation": float(np.abs(p - q).sum() / 2),
                       "pre_start_share": float(daily.loc[daily.index < 0].sum() / actual_total),
                       "prior_pre_start_share": float(p[union < 0].sum()),
                       "outside_2013_support_share": float(daily.loc[~daily.index.isin(support)].sum() / actual_total),
                       "window_days": len(rows), "active_days": int((daily > 0).sum()),
                       "zero_policy_rate": actual_total / len(rows),
                       "unknown_mask_rate": actual_total / int((daily > 0).sum())})
    return result


def validate_mechanisms(settings: dict, calibration: dict, frame: pd.DataFrame, events: list[dict]) -> dict:
    ablations = []
    for effect in EFFECTS:
        other, _ = generate(settings, calibration, disabled=effect)
        delta = (frame.enrollments.to_numpy() - other.enrollments.to_numpy() if effect == "noise"
                 else frame.expected_rate.to_numpy() - other.expected_rate.to_numpy())
        ablations.append({"effect": effect, "l1_change": float(np.abs(delta).sum()),
                          "changed_rows": int(np.count_nonzero(np.abs(delta) > 1e-10))})
    strengths = []
    for strength in (0.5, 2.0):
        other, _ = generate(settings, calibration, strength=strength)
        strengths.append({"strength": strength, "sum_expected": float(other.expected_rate.sum()),
                          "l1_change": float(np.abs(frame.expected_rate - other.expected_rate).sum()),
                          "nonnegative_integer": bool(other.enrollments.ge(0).all())})
    fully = [event for event in events if not event["partial"]]
    max_volume_delta = max(abs(e["full_expected_volume"] / e["base_volume"] - 1) for e in fully)
    per_course = []
    for course, rows in frame.groupby("course_code", sort=True):
        prior = calibration["parameters"][course]
        per_course.append({"course_code": course, "volume": prior["volume"], "fallback": prior["fallback"],
                           "realized_total": int(rows.enrollments.sum()), "expected_total": float(rows.expected_rate.sum()),
                           "realized_vs_expected_fraction": float(rows.enrollments.sum() / rows.expected_rate.sum() - 1),
                           "profile_sum": float(sum(prior["profile"]))})
    if any(row["changed_rows"] == 0 for row in ablations) or max_volume_delta > settings["volume_tolerance_fraction"]:
        raise ContractError("mechanism ablation or fully covered expected-volume diagnostic failed")
    return {"ablations": ablations, "strength_sensitivity": strengths,
            "fully_covered_cohort_count": len(fully), "partial_cohort_count": len(events) - len(fully),
            "max_fully_covered_expected_volume_difference": max_volume_delta, "per_course": per_course}


def run_pipeline(root: Path) -> dict:
    root = Path(root).resolve()
    frame, sources = verify_observed(root)
    settings = load_settings(root / "config/simulation.yaml")
    train = frame.loc[frame.code_presentation.str.startswith("2013")].copy()
    record = freeze(root, settings, train, sources)  # persisted BEFORE sensitivity2014 access
    config_hash = sha256(root / "config/simulation.yaml")
    frozen_hash = record["sha256"]
    calibration = copy.deepcopy(record["payload"]["calibration"])
    synthetic, events = generate(settings, calibration)
    validation = validate_mechanisms(settings, calibration, synthetic, events)
    sensitivity_started = utc_now()
    sensitivity = sensitivity_2014(frame.loc[frame.code_presentation.str.startswith("2014")].copy(), calibration)
    if (canonical_hash({"calibration": calibration,
                        "assumptions_sha256": record["payload"]["assumptions_sha256"], "sources": sources}) != frozen_hash
            or sha256(root / "config/simulation.yaml") != config_hash):
        raise ContractError("frozen calibration/config changed during sensitivity")
    contract = {"provenance": "SYNTHETIC", "time_basis": "ASSUMED_CALENDAR", "sources": sources,
                "runtime_versions": {"python": platform.python_version(), "numpy": np.__version__,
                                     "pandas": pd.__version__, "pyarrow": pa.__version__},
                "config_sha256": config_hash, "frozen_calibration_sha256": frozen_hash,
                "frozen_at": record["frozen_at"], "generator_sha256": sha256(root / "src/data/simulate.py"),
                "feature_allowlist": settings["feature_allowlist"], "diagnostic_only_fields": sorted(DIAGNOSTICS),
                "events": events, "calendar_config": {key: settings[key] for key in (
                    "schedule_known_at", "term_start_month_days", "semester_duration_days", "semester_start_window",
                    "semester_end_window", "holiday_month_days", "campaign_month_days", "campaign_duration_days")},
                "domain_source": DOMAIN_SOURCE, "mapping_version": DOMAIN_VERSION,
                "field_provenance": {column: (DOMAIN_SOURCE if column in {"published_domain", "published_domain_source"} else
                    "DERIVED_EXTERNAL_METADATA_VERSION" if column == "module_domain_mapping_version" else
                    "DERIVED_FROM_SYNTHETIC" if column in {"series_id", "time_index", "expected_rate", "noise_component"}
                    else "OBSERVED_CATALOG_CODE" if column == "course_code" else "SYNTHETIC_OR_ASSUMED_CONFIG")
                    for column in synthetic}, "validation": validation,
                "limitations": "simulation-internal mechanisms only; no model accuracy/external validity/causal effects"}
    table = pa.Table.from_pandas(synthetic, preserve_index=False)
    table = table.replace_schema_metadata({**(table.schema.metadata or {}),
                                           b"oulad_task103": json.dumps(contract, sort_keys=True).encode()})
    output = root / OUTPUT
    if output.resolve() != output:
        raise ContractError("output path must not traverse symlinks")
    pq.write_table(table, output, compression="snappy", version="2.6")
    _reports(root, settings, record, config_hash, sensitivity_started, synthetic, validation, sensitivity)
    return {"rows": len(synthetic), "columns": len(synthetic.columns), "enrollments": int(synthetic.enrollments.sum()),
            "sha256": sha256(output), "config_sha256": config_hash, "freeze_sha256": frozen_hash,
            "training_dated_total": calibration["training_dated_total"],
            "training_run_count": calibration["training_run_count"],
            "sensitivity_run_count": len(sensitivity),
            "volume_mismatch_count": sum(abs(r["volume_difference_fraction"]) > settings["volume_tolerance_fraction"]
                                         for r in sensitivity)}


def _reports(root, settings, record, config_hash, sensitivity_started, frame, validation, sensitivity):
    calibration = record["payload"]["calibration"]
    rows = "\n".join(f"| {r['course_code']} | {r['volume']:.6f} | {r['fallback']} | {r['realized_total']} | "
                     f"{r['expected_total']:.3f} | {r['realized_vs_expected_fraction']:.3%} |"
                     for r in validation["per_course"])
    ablations = "\n".join(f"| {r['effect']} | {r['changed_rows']} | {r['l1_change']:.6f} |" for r in validation["ablations"])
    strengths = "\n".join(f"| {r['strength']} | {r['sum_expected']:.3f} | {r['l1_change']:.3f} |"
                          for r in validation["strength_sensitivity"])
    common = (f"Config SHA256={config_hash}; freeze SHA256={record['sha256']}; "
              f"observed SHA256={record['payload']['sources']['observed_sha256']}.\n\n")
    (root / "reports/simulation-validation.md").write_text(
        "# TASK-103 — Kiểm chứng simulation\n\n" + common
        + f"[Synthetic Parquet](../{OUTPUT}): SHA256={sha256(root / OUTPUT)};{len(frame)}rows/{len(frame.columns)}columns; "
        "7courses×1096days,2024-01-01..2026-12-31. SYNTHETIC/ASSUMED_CALENDAR, không observed history.\n\n"
        f"Calibration chỉ2013:{calibration['training_run_count']}runs/{calibration['training_dated_total']}dated signups. "
        "Volume=mean run totals; profile=count-weighted empirical PMF trên support2013. CCC không có2013, "
        "volume=pooled mean9runs, profile=pooled event counts, không lấy2014. Zero-vs-mask không đổi totals/PMF khi dùng count weighting; thay đổi rate denominator, không impute undated.\n\n"
        "| Course | Prior volume | CCC fallback | Realized export total | Expected export total | Realized/expected−1 |\n"
        "|---|---:|---|---:|---:|---:|\n" + rows
        + "\n\n## Mechanism ablation\n\n| Effect disabled | Changed rows | L1 change |\n|---|---:|---:|\n" + ablations
        + "\n\nBỏ từng effect và giữ prior cố định; so expected_rate, riêng noise so integer target với deterministic nearest-integer. "
        "Đây là kiểm cơ chế generator, không causal inference hoặc independent forecast accuracy. Full-cohort seasonal normalization "
        "giữ volume quanh prior, trend thay volume chậm; không normalize lại partial cohort sau khi cắt export window.\n\n"
        "| Scenario effect strength | Total expected | L1 change vs main |\n|---:|---:|---:|\n" + strengths
        + f"\n\nFully covered cohorts={validation['fully_covered_cohort_count']};partial cohorts={validation['partial_cohort_count']}; "
        f"max expected-volume deviation={validation['max_fully_covered_expected_volume_difference']:.3%} "
        "vs proposed20% diagnostic A-023. Đây là expected full-cohort volumes, không realized cohort attribution "
        "vì exported target là Poisson tổng contributions/ngày. Realized/expected export totals report riêng ở bảng. "
        "Empirical2013 profile reconstruction là by-construction, không independent realism validation.\n\n"
        "Padding322days hai bên; cohorts ngoài exported start/end có thể đóng góp bên trong, "
        "events/partial/full volumes và normalizer trong metadata oulad_task103. Calendar startFeb1/Oct1, duration250days, "
        "holiday/campaign schedules và factors đều ASSUMED. Không suy weekday/campaign effect thật từ OULAD.\n\n"
        "Test evidence/state tại [review TASK-103](../specs/review-report.md#task-103--kết-quả-thực-chạy); "
        "report generated không tự nhận tests PASS. Seed43/44 chỉ stress, không independent histories. "
        "Q-004/Q-011 PENDING; không model accuracy/external validity/ROI claim.\n", encoding="utf-8")
    lines = "\n".join(
        f"| {r['course_code']}/{r['presentation']} | {r['known_signups']} | {r['prior_volume']:.3f} | "
        f"{r['volume_difference_fraction']:.2%} | {'MISMATCH' if abs(r['volume_difference_fraction']) > settings['volume_tolerance_fraction'] else 'WITHIN_DIAGNOSTIC'} | "
        f"{r['profile_total_variation']:.4f} | {r['pre_start_share']:.4%} | {r['outside_2013_support_share']:.4%} | "
        f"{r['zero_policy_rate']:.4f}/{r['unknown_mask_rate']:.4f} | {r['fallback']} |" for r in sensitivity)
    mismatch = sum(abs(r["volume_difference_fraction"]) > settings["volume_tolerance_fraction"] for r in sensitivity)
    (root / "reports/oulad-2014-sensitivity.md").write_text(
        "# TASK-103 — OULAD2014 post-freeze sensitivity\n\n" + common
        + f"Freeze persisted at {record['frozen_at']}; sensitivity2014 started at {sensitivity_started}; "
        f"creator={record['creator_role']}. Prior exposure: {record['prior_2014_exposure']}. "
        "Full-snapshot integrity/schema/reconciliation được verify trước freeze, không dùng2014 fitting/tuning.\n\n"
        "| Course/run | Known signups | Frozen2013 volume | Volume difference | ±20%diagnostic | Profile TV | Pre-start share | Outside2013support share | Zero/mask rate | CCC fallback |\n"
        "|---|---:|---:|---:|---|---:|---:|---:|---|---|\n" + lines
        + f"\n\n{len(sensitivity)}runs2014/{sum(r['known_signups'] for r in sensitivity)}dated records; "
        f"volume mismatch={mismatch}/{len(sensitivity)} theo proposed±20%, không sửa prior hoặc nới threshold sau khi xem2014. "
        "TV=0.5×sum|PMF2013−PMF2014| trên union relative support, giữ mass2014 ngoài train support; "
        "không renormalize/truncate để che mismatch. B/J giữ tách riêng, không absolute calendar. "
        "Zero/mask rates là signups/window-days vs signups/active-days, không estimates true missing demand; "
        "45undated vẫn quarantine theo TASK-102 metadata.\n\n"
        "Đây là distributional sensitivity sau freeze, không blinded holdout, model accuracy, causal effect hoặc external-generalization proof. "
        "Config/parameter hashes giữ nguyên sau sensitivity; nếu đổi prior/assumptions cần version/evaluation mới, "
        "không overwrite freeze hoặc retune từ2014. Q-004/Q-011 PENDING.\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="TASK-103 only: frozen synthetic generator + sensitivity")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    try:
        result = run_pipeline(args.root)
    except (ContractError, OSError, ValueError) as error:
        parser.exit(1, f"TASK-103 failed: {error}\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
