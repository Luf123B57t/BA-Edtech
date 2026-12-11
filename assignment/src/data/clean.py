"""TASK-106: validate/deduplicate enrollment copies; never rewrite frozen inputs.

AI-assisted internal implementation authorized by the user; instructor consent pending.
No raw-row scan, generator call, learned cleaning, imputation or post-cleaning EDA.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from src.data.aggregate import COLUMNS, METADATA_KEY, TARGET
from src.data.audit import ContractError, sha256

CLEAN_VERSION = "TASK106-v1"
CLEAN_KEY = b"oulad_task106"
DOMAINS = {"AAA": "Social Sciences", "BBB": "Social Sciences", "CCC": "STEM",
           "DDD": "STEM", "EEE": "STEM", "FFF": "STEM", "GGG": "Social Sciences"}
DOMAIN_SOURCE = "EXTERNAL_VERIFIED_PAPER_TABLE_1"
MAPPING_VERSION = "OULAD_2017_TABLE_1"
INPUTS = {"observed": "data/derived/observed-enrollment.parquet",
          "synthetic": "data/derived/synthetic-enrollment.parquet"}
OUTPUTS = {"observed": "data/processed/observed-enrollment-clean.parquet",
           "synthetic": "data/processed/synthetic-enrollment-clean.parquet"}
# Approved frozen byte identities, verified at preflight. Not a pre-TASK-104 baseline.
INPUT_HASHES = {
    "observed": "2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c",
    "synthetic": "e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0",
}
KEYS = {"observed": ["code_module", "code_presentation", "relative_day"],
        "synthetic": ["scenario_id", "course_code", "date"]}
SYNTHETIC_TYPES = {
    "scenario_id": "string", "series_id": "string", "course_code": "string",
    "date": "timestamp[ns]", "time_index": "int64", "enrollments": "int64",
    "coverage_status": "string", "scenario_group": "string",
    "event_known_at": "timestamp[ns, tz=UTC]", "provenance": "string",
    "calibration_partition": "string", "generator_version": "string", "seed": "int64",
    "trend_factor": "double", "weekday_factor": "double", "semester_factor": "double",
    "holiday_factor": "double", "campaign_factor": "double", "expected_rate": "double",
    "noise_component": "double", "semester_start_flag": "bool", "semester_end_flag": "bool",
    "holiday_flag": "bool", "campaign_flag": "bool", "published_domain": "string",
    "published_domain_source": "string", "module_domain_mapping_version": "string",
}
RULES = [
    "FAIL_UNKNOWN_SCHEMA_LABEL_NULL_TARGET_NEGATIVE_OR_NONINTEGER",
    "REMOVE_EXACT_FULL_ROW_DUPLICATES_ONLY;FAIL_CONFLICTING_BUSINESS_KEY",
    "MANY_TO_ONE_PUBLISHED_DOMAIN_VALIDATION_WITH_COUNT_CONSERVATION",
    "KEEP_A009_ZERO_UNKNOWN_MASK_AND_DECLARED_RELATIVE_WINDOWS",
    "KEEP_UNDATED_RUN_QUARANTINE;NO_DATE_IMPUTATION",
    "FAIL_SYNTHETIC_GAPS;KEEP_VALID_SCENARIO_GROUP_NULL",
    "RETAIN_NEGATIVE_RELATIVE_DAYS_AND_DQ009_PEAK;NO_CAPPING",
    "NO_AUXILIARY_VLE_DEMOGRAPHICS_SCAN_OR_2014_RETUNE",
]
DQ = [
    {"id": "DQ-001", "evidence": "P0A:45 undated; observed quarantine metadata rechecked",
     "action": "KEEP_RUN_QUARANTINE_NO_DATE_IMPUTATION", "effect": "0 timed rows added or removed",
     "status": "QUARANTINED", "limitation": "45 dates remain unknown, no allocation"},
    {"id": "DQ-002", "evidence": "INHERITED_P0A:787170 VLE exact duplicates;2195960 business excess;NOT_RESCANNED",
     "action": "EXCLUDE_VLE_FROM_ENROLLMENT", "effect": "No VLE repair or target join",
     "status": "OUT_OF_SCOPE/DEFERRED", "limitation": "Click grain needs separate task if requested"},
    {"id": "DQ-003", "evidence": "Relative date/window metadata rechecked; exact historic dates unavailable",
     "action": "KEEP_RELATIVE_TIME", "effect": "No calendar conversion",
     "status": "RETAINED_LIMITATION", "limitation": "No historic weekdays/holidays identifiable"},
    {"id": "DQ-004", "evidence": "7/7 Table1 mapping verified locally; missing CSV categories inherited from P0A",
     "action": "VERIFY_EXTERNAL_DOMAIN_ONLY", "effect": "M:1; no observed category column added",
     "status": "PENDING_Q004", "limitation": "Rubric equivalence pending; campaigns/capacity still assumed"},
    {"id": "DQ-005", "evidence": "22 windows;3291active+2660recorded-zero;zero/mask counters rechecked",
     "action": "KEEP_A009_AND_UNKNOWN_MASK", "effect": "No zero outside W or missing-day interpolation",
     "status": "PRESERVED_SENSITIVITY", "limitation": "44.698370% no-row share is not missing-demand rate"},
    {"id": "DQ-006", "evidence": "INHERITED_P0A auxiliary nulls:Exam11,score173,VLEweeks5243each,imd1111;NOT_RESCANNED",
     "action": "NO_AUXILIARY_GLOBAL_DROP_OR_IMPUTATION", "effect": "No auxiliary/student rows processed",
     "status": "OUT_OF_SCOPE/DEFERRED", "limitation": "Per-field policy needed only if later authorized"},
    {"id": "DQ-007", "evidence": "INHERITED_P0A:imd_band10-20 label inconsistency;NOT_RESCANNED",
     "action": "NO_DEMOGRAPHIC_NORMALIZATION", "effect": "No demographic processing",
     "status": "OUT_OF_SCOPE/DEFERRED", "limitation": "Explicit mapping/privacy review required if used"},
    {"id": "DQ-008", "evidence": "INHERITED_P0A:1801 shared2013/2014;3538 multi-run students;NOT_RESCANNED",
     "action": "DEFER_ENTITY_OVERLAP_TO_TASK202", "effect": "No IDs/features/independence claim",
     "status": "DEFERRED_TASK202", "limitation": "Chronological split is not entity-independent proof"},
    {"id": "DQ-009", "evidence": "Rechecked FFF/2014B relative_day=-22,count114;negative dated sum32312",
     "action": "RETAIN_PEAK_AND_VALID_NEGATIVES", "effect": "No deletion/capping/winsorization",
     "status": "REVIEW_REQUIRED", "limitation": "Observed cause UNKNOWN; EDA flags inherited, no causal campaign claim"},
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)


def mapping_from_document(path: Path) -> pd.DataFrame:
    rows = []
    for line in path.read_text().splitlines():
        parts = [v.strip() for v in line.split("|")[1:-1]]
        if parts and re.fullmatch("[A-Z]{3}", parts[0]):
            rows.append(parts)
    mapping = pd.DataFrame(rows, columns=["course_code", "published_domain",
                                         "published_domain_source", "mapping_version"])
    validate_mapping(mapping)
    return mapping


def validate_mapping(mapping: pd.DataFrame) -> None:
    required = ["course_code", "published_domain", "published_domain_source", "mapping_version"]
    require(set(required).issubset(mapping.columns), "mapping schema missing")
    require(not mapping[required].isna().any().any(), "mapping null")
    require(len(mapping) == 7 and not mapping.course_code.duplicated().any(), "mapping missing/collision")
    require(mapping.set_index("course_code").published_domain.to_dict() == DOMAINS, "mapping domain conflict")
    require(mapping.published_domain_source.eq(DOMAIN_SOURCE).all(), "mapping source conflict")
    require(mapping.mapping_version.eq(MAPPING_VERSION).all(), "mapping version conflict")


def enrich_for_audit(frame: pd.DataFrame, kind: str, mapping: pd.DataFrame) -> pd.DataFrame:
    """Temporary M:1 enrichment only; output schema is not expanded."""
    validate_mapping(mapping)
    label = "code_module" if kind == "observed" else "course_code"
    target = TARGET if kind == "observed" else "enrollments"
    require(frame[label].notna().all() and frame[label].isin(DOMAINS).all(), "unknown/missing course label")
    left = frame.drop(columns=["published_domain"], errors="ignore")
    right = mapping[["course_code", "published_domain"]].rename(columns={"course_code": label})
    joined = left.merge(right, on=label, how="left", validate="many_to_one", sort=False)
    require(len(joined) == len(frame) and joined[target].sum() == frame[target].sum(), "domain join changes counts")
    if kind == "synthetic":
        expected = frame.course_code.map(DOMAINS)
        require(frame.published_domain.eq(expected).all(), "published_domain conflict")
        require(frame.published_domain_source.eq(DOMAIN_SOURCE).all(), "published_domain_source conflict")
        require(frame.module_domain_mapping_version.eq(MAPPING_VERSION).all(), "mapping version conflict")
    return joined


def app_metadata(table: pa.Table, kind: str) -> dict:
    key = METADATA_KEY if kind == "observed" else b"oulad_task103"
    try:
        value = json.loads(table.schema.metadata[key])
    except (KeyError, TypeError, ValueError):
        raise ContractError("required application metadata missing/invalid") from None
    require(isinstance(value, dict), "application metadata is not object")
    return value


def _schema(table: pa.Table, kind: str) -> None:
    observed = {k: ("int64" if v == "Int64" else v) for k, v in COLUMNS.items()}
    types = observed if kind == "observed" else SYNTHETIC_TYPES
    require(table.column_names == list(types), "column names/order mismatch")
    require({f.name: str(f.type) for f in table.schema} == types, "Arrow dtype mismatch")


def _records_map(records: list, *, quarantine: bool) -> dict:
    require(isinstance(records, list), "run metadata must be an array")
    result = {}
    for row in records:
        require(isinstance(row, dict), "run metadata row must be object")
        module, presentation = row.get("code_module"), row.get("code_presentation")
        require(module in DOMAINS and isinstance(presentation, str)
                and re.fullmatch(r"20\d{2}[BJ]", presentation) is not None, "metadata run label invalid")
        key = (module, presentation)
        require(key not in result, "duplicate run metadata key")
        if quarantine:
            count = row.get("undated_count")
            require(type(count) is int and count > 0, "invalid quarantine count")
            result[key] = count
        else:
            lo, hi = row.get("window_start"), row.get("window_end")
            require(type(lo) is int and type(hi) is int and lo <= hi, "invalid window metadata")
            result[key] = (lo, hi)
    return result


def _observed(frame: pd.DataFrame, meta: dict) -> None:
    require(meta.get("contract_version") == "TASK102-v1" and meta.get("estimand") == TARGET
            and meta.get("time_basis") == "RELATIVE"
            and meta.get("zero_policy") == "A-009_ZERO_COMPLETE_ONLY_WITHIN_W_RUN"
            and meta.get("true_enrollment_demand") == "UNKNOWN"
            and meta.get("provenance") == "DERIVED_FROM_OBSERVED", "observed estimand/policy mismatch")
    require(set(meta.get("field_provenance", {})) == set(COLUMNS), "observed field provenance mismatch")
    require(frame.drop(columns="unknown_mask_signups").notna().all().all(), "unexpected observed null")
    require(frame.code_presentation.str.fullmatch(r"20\d{2}[BJ]").all(), "presentation label invalid")
    require(frame[TARGET].ge(0).all() and frame.undated_count.ge(0).all(), "negative count")
    require(frame.missing_day_mask.equals(frame[TARGET].eq(0)), "recorded-zero mask mismatch")
    require(frame.unknown_mask_signups.isna().equals(frame.missing_day_mask), "unknown-mask null mismatch")
    active = ~frame.missing_day_mask
    require(np.array_equal(frame.loc[active, "unknown_mask_signups"].to_numpy(dtype="int64"),
                           frame.loc[active, TARGET].to_numpy()), "unknown-mask value mismatch")
    windows = _records_map(meta.get("observation_window"), quarantine=False)
    quarantine = _records_map(meta.get("undated_quarantine"), quarantine=True)
    groups = list(frame.groupby(["code_module", "code_presentation"], sort=True))
    require(set(windows) == {key for key, _ in groups}, "window/run coverage mismatch")
    for key, group in groups:
        lo, hi = windows[key]
        days = np.sort(group.relative_day.to_numpy())
        require(len(days) == hi-lo+1 and days[0] == lo and days[-1] == hi
                and np.all(np.diff(days) == 1), "observed W gap/out-of-window")
        require(group.observation_window_start.eq(lo).all() and group.observation_window_end.eq(hi).all(),
                "row window metadata mismatch")
        require(group.undated_count.eq(quarantine.get(key, 0)).all(), "run quarantine mismatch")
        dated_days = group.loc[group[TARGET].gt(0), "relative_day"]
        require(len(dated_days) > 0 and dated_days.min() == lo and dated_days.max() == hi,
                "window must bound known dated records")


def _synthetic(frame: pd.DataFrame, meta: dict, settings: dict) -> None:
    require(meta.get("provenance") == "SYNTHETIC" and meta.get("time_basis") == "ASSUMED_CALENDAR",
            "synthetic provenance/time mismatch")
    require(set(meta.get("field_provenance", {})) == set(SYNTHETIC_TYPES), "synthetic field provenance mismatch")
    require(frame.drop(columns="scenario_group").notna().all().all(), "unexpected synthetic null")
    require(frame.scenario_group.isna().all(), "scenario_group must remain disabled/null")
    require(frame.enrollments.ge(0).all(), "negative target")
    require(frame.coverage_status.eq("COMPLETE").all() and frame.provenance.eq("SYNTHETIC").all(),
            "synthetic coverage/label mismatch")
    require(frame.generator_version.eq(settings["generator_version"]).all()
            and frame.seed.eq(settings["seed"]).all(), "generator/seed label mismatch")
    require(frame.series_id.eq(frame.scenario_id + ":" + frame.course_code).all(), "series_id collision")
    require(frame.event_known_at.eq(pd.Timestamp(settings["schedule_known_at"])).all(), "schedule provenance mismatch")
    require(frame.date.eq(frame.date.dt.normalize()).all(), "date must be daily midnight")
    days = pd.date_range(settings["start_date"], settings["end_date"], freq="D")
    require(len(days) > 0, "empty synthetic calendar")
    require((frame.date - days[0]).dt.days.eq(frame.time_index).all(), "time_index mismatch")
    for _, group in frame.groupby(["scenario_id", "course_code"], sort=True):
        require(pd.DatetimeIndex(group.date.sort_values()).equals(days), "synthetic missing day/out-of-calendar")
    for _, group in frame.groupby("scenario_id"):
        require(set(group.course_code) == set(DOMAINS), "scenario missing course")
    factors = ["trend_factor", "weekday_factor", "semester_factor", "holiday_factor", "campaign_factor"]
    require(np.isfinite(frame[factors + ["expected_rate", "noise_component"]]).all().all(), "nonfinite diagnostic")
    require(frame[factors].gt(0).all().all() and frame.expected_rate.ge(0).all(), "invalid diagnostic range")
    require(np.allclose(frame.noise_component, frame.enrollments-frame.expected_rate, rtol=0, atol=1e-10),
            "diagnostic identity mismatch")
    banned = set(factors + ["expected_rate", "noise_component", "enrollments"])
    allowed = meta.get("feature_allowlist", [])
    require(len(allowed) == 8 and set(allowed).issubset(frame.columns) and not banned.intersection(allowed),
            "feature policy mismatch")
    require(meta.get("domain_source") == DOMAIN_SOURCE and meta.get("mapping_version") == MAPPING_VERSION,
            "external metadata provenance mismatch")


def profile(table: pa.Table, kind: str, mapping: pd.DataFrame) -> dict:
    frame = table.to_pandas()
    meta = app_metadata(table, kind)
    target = TARGET if kind == "observed" else "enrollments"
    label = "code_module" if kind == "observed" else "course_code"
    enriched = enrich_for_audit(frame, kind, mapping)
    result = {
        "rows": len(frame), "columns": len(frame.columns), "unique_keys": len(frame.drop_duplicates(KEYS[kind])),
        "full_duplicate_excess": int(frame.duplicated().sum()),
        "key_duplicate_excess": int(frame.duplicated(KEYS[kind]).sum()), "target_sum": int(frame[target].sum()),
        "nulls": {name: int(frame[name].isna().sum()) for name in frame},
        "by_course": {str(k): int(v) for k, v in frame.groupby(label)[target].sum().items()},
        "by_domain": {str(k): int(v) for k, v in enriched.groupby("published_domain")[target].sum().items()},
        "target_zero_rows": int(frame[target].eq(0).sum()),
    }
    if kind == "observed":
        quarantine = _records_map(meta["undated_quarantine"], quarantine=True)
        result.update({"runs": [], "undated_quarantine": sum(quarantine.values()),
                       "quarantine_runs": len(quarantine), "regular_grid_missing_days": 0,
                       "negative_dated_sum": int(frame.loc[frame.relative_day.lt(0), target].sum()),
                       "relative_min": int(frame.relative_day.min()) if len(frame) else None,
                       "relative_max": int(frame.relative_day.max()) if len(frame) else None})
        for (module, presentation), group in frame.groupby(["code_module", "code_presentation"], sort=True):
            lo, hi = int(group.observation_window_start.iloc[0]), int(group.observation_window_end.iloc[0])
            result["regular_grid_missing_days"] += max(0, hi-lo+1-group.relative_day.nunique())
            result["runs"].append({"module": module, "presentation": presentation, "rows": len(group),
                "dated": int(group[target].sum()), "min_day": int(group.relative_day.min()),
                "max_day": int(group.relative_day.max()), "window_start": lo, "window_end": hi,
                "active_days": int(group[target].gt(0).sum()), "zero_days": int(group[target].eq(0).sum()),
                "unknown_nulls": int(group.unknown_mask_signups.isna().sum()),
                "undated_count": quarantine.get((module, presentation), 0)})
    else:
        result.update({"date_min": str(frame.date.min().date()), "date_max": str(frame.date.max().date()),
                       "scenarios": int(frame.scenario_id.nunique()), "courses": int(frame.course_code.nunique()),
                       "dates": int(frame.date.nunique()), "scenario_group_nulls": int(frame.scenario_group.isna().sum())})
    return result


def clean_table(table: pa.Table, kind: str, mapping: pd.DataFrame, *,
                settings: dict | None = None, lineage: dict | None = None) -> tuple[pa.Table, dict]:
    """Pure content cleaner: exact dedup + canonical key order, otherwise validation only."""
    require(kind in KEYS, "unknown dataset kind")
    _schema(table, kind)
    meta = app_metadata(table, kind)
    frame = table.to_pandas()
    # Exact full-row copies are removable evidence; remaining key collisions are not.
    unique = frame.drop_duplicates()
    require(not unique.duplicated(KEYS[kind]).any(), "conflicting business key: FAIL/QUARANTINE")
    unique = unique.sort_values(KEYS[kind], kind="stable")
    candidate = table.take(pa.array(unique.index.to_numpy(dtype="int64")))
    clean_frame = candidate.to_pandas()
    enrich_for_audit(clean_frame, kind, mapping)
    if kind == "observed":
        _observed(clean_frame, meta)
    else:
        require(isinstance(settings, dict), "synthetic settings required")
        _synthetic(clean_frame, meta, settings)
    before, after = profile(table, kind, mapping), profile(candidate, kind, mapping)
    removed = before["rows"]-after["rows"]
    audit = {"before": before, "after": after, "exact_rows_removed": removed,
             "target_removed_with_exact_copies": before["target_sum"]-after["target_sum"],
             "content_equal": table.equals(candidate, check_metadata=False)}
    require(removed == before["full_duplicate_excess"], "dedup row reconciliation mismatch")
    record = {"clean_version": CLEAN_VERSION, "dataset": kind,
              "lineage": lineage or {"source": "IN_MEMORY_TEST_FIXTURE"},
              "rules": RULES, "dq_dispositions": DQ, "audit": audit,
              "metadata_policy": "Original application/pandas metadata retained; added oulad_task106 only",
              "execution": "python3 -B -m src.data.clean --root .",
              "runtime": {"python": platform.python_version(), "pandas": pd.__version__,
                          "numpy": np.__version__, "pyarrow": pa.__version__}}
    metadata = dict(table.schema.metadata or {})
    metadata[CLEAN_KEY] = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    return candidate.replace_schema_metadata(metadata), audit


def parquet_bytes(table: pa.Table) -> bytes:
    buffer = pa.BufferOutputStream()
    pq.write_table(table, buffer, compression="snappy", version="2.6")
    return buffer.getvalue().to_pybytes()


def _markdown(rows: list[dict]) -> str:
    frame = pd.DataFrame(rows)
    def fmt(v):
        return str(v).replace("|", "/").replace("\n", " ")
    return "\n".join(["| " + " | ".join(frame.columns) + " |", "|" + "|".join(["---"]*len(frame.columns)) + "|"]
                     + ["| " + " | ".join(fmt(v) for v in row) + " |"
                        for row in frame.itertuples(index=False, name=None)])


def render_report(audits: dict, output_hashes: dict, lineage: dict) -> str:
    overview, nulls, groups, windows = [], [], [], []
    for kind, audit in audits.items():
        b, a = audit["before"], audit["after"]
        for metric in ["rows", "columns", "unique_keys", "full_duplicate_excess", "key_duplicate_excess",
                       "target_sum", "target_zero_rows"]:
            overview.append({"dataset": kind, "metric": metric, "before": b[metric], "after": a[metric]})
        for column in b["nulls"]:
            nulls.append({"dataset": kind, "field": column, "before_nulls": b["nulls"][column],
                          "after_nulls": a["nulls"][column],
                          "policy": "VALID_NULL" if column in {"unknown_mask_signups", "scenario_group"} else "REQUIRED_NON_NULL"})
        for dimension in ["by_course", "by_domain"]:
            for key in b[dimension]:
                groups.append({"dataset": kind, "dimension": dimension, "label": key,
                               "before_sum": b[dimension][key], "after_sum": a[dimension][key]})
    for b, a in zip(audits["observed"]["before"]["runs"], audits["observed"]["after"]["runs"]):
        windows.append({"run": b["module"]+"/"+b["presentation"],
            "rows_before": b["rows"], "rows_after": a["rows"], "dated_before": b["dated"], "dated_after": a["dated"],
            "W_before": str([b["window_start"], b["window_end"]]),
            "W_after": str([a["window_start"], a["window_end"]]),
            "active_before_after": str([b["active_days"], a["active_days"]]),
            "zero_before_after": str([b["zero_days"], a["zero_days"]]),
            "masked_null_before_after": str([b["unknown_nulls"], a["unknown_nulls"]]),
            "undated_run_before_after": str([b["undated_count"], a["undated_count"]])})
    hashes = [{"dataset": k, "input_path": INPUTS[k], "input_sha256": INPUT_HASHES[k],
               "output_path": OUTPUTS[k], "output_sha256": output_hashes[k]} for k in INPUTS]
    return f"""# TASK-106 — Data cleaning / reconciliation

**Technical cleaning PASS — STOP_AFTER_TASK_106.** AI-assisted nội bộ theo [prompt](../CODEX_TASK106_DATA_CLEANING_PROMPT.md); không instructor consent/student-authored/submission approval.
TASK-105 giữ DONE/ACCEPTED_WITH_LIMITATIONS. TASK-107 TODO; không post-cleaning EDA hoặc sửa notebook/figures.
Q-004/Q-011/G4 PENDING; cloud/publication DEFERRED.

## Nguồn và thay đổi thực tế

Chỉ đọc hai frozen Parquet; không raw/student-level/VLE/demographic scan, không generator/calibration/2014 retune.
Cả hai inputs hợp lệ: **no-op về nội dung**; exact duplicates0, conflicting keys0, không null/value/label sửa.
Hai cleaned outputs riêng giữ **9/27 columns và Arrow types/order**; thêm metadata key `oulad_task106`, không thêm cột QA.
Metadata gốc `oulad_task102`/`oulad_task103`/`pandas` giữ bytes; không gán `clean` thành observed true demand.
Output file hashes khác input vì thêm metadata và serialization, không phải dữ liệu thay đổi.

## E-121…E-125

| Evidence / FR | Status | Evidence và giới hạn |
|---|---|---|
| E-121 / FR-023 | PASS — runtime invariants | Relative W/zero/mask/45quarantine giữ nguyên; FIX-01..06 trong focused tests, kết quả suite tại review-report |
| E-122 / FR-024 | PASS | Exact dedup policy + key-collision fail; actual0duplicates;M:1/count conservation |
| E-123 / FR-025 | PASS kỹ thuật | Mapping7/7 Table1/source/version;không mergeB/J/đổi labels;Q-004rubric PENDING |
| E-124 / FR-026 | PASS — dispositions | Đủ9DQ cóevidence/action/effect/limitation/status;không giả sửaVLE/auxiliary/overlap |
| E-125 / FR-027 | PASS — cleaning reconciliation component | Before/after/grain/schema/content/metadata roundtrip;fullAC-FR-027post-cleanEDA/plotdelta NOT_RUN — TASK-107 |

Các PASS là invariant/roundtrip của pipeline, **không tự chứng nhận pytest**. Actual focused test command/count/result tại [review](../specs/review-report.md#task-106--evidence-thực-chạy).
FR-027 toàn bộ vẫn PLANNED chờ TASK-107; technical TASK-106 không đòi tự chạy task kế tiếp.

## Before / after — toàn bảng

{_markdown(overview)}

Observed:22runs,5951Wdays=3291active+2660recorded-zero;sum32548dated+45run-levelquarantine=32593.
W run coverage không thiếu row; outsideW=UNKNOWN/OUT_OF_WINDOW, không zero-fill. No-row share2660/5951=44.698370%, không measured missing-demand rate.
Unknown-mask có3291eligible và cùngsum32548;zero-complete có5951eligible;không impute45dates.
Synthetic:7672rows=7courses×1096dates,2024-01-01..2026-12-31;no gaps,same62247target,2111zero course-days.
scenario_group NULL7672 làhợp lệ,unknown_mask NULL2660 cóýnghĩa;không globaldrop/impute.

### Nulls theo ý nghĩa

{_markdown(nulls)}

### Course / domain conservation

{_markdown(groups)}

Domain chỉ enrichment tạm để validate/report, không thêm field vào observedoutput. M:1mapping7/7 từ [Table1metadata](../docs/metadata/module-domain.md).
Không SIM_CAT thay published_domain;B/J/presentation labels giữ nguyên.

### Từng run: W, masks và quarantine

{_markdown(windows)}

Run-levelundated column lặp daily:chỉ đọcmetadata/runquarantine,không cộng cột theo5951rows.
Negative datedsum32312 giữnguyên;relative range[-322,167]. Không exacthistoricstart_date suyra từ offsets.

## Rule và DQ dispositions

Exact full-row duplicate được drop chỉ khi mọi field/null giống nhau;target delta giải thích bằng exact copies.
Sau dedup nếu businesskey collision còn lại → ContractError(FAIL/QUARANTINE), không chọnrow/cộngtarget;không xuất artifactlỗi.
Unknown/conflicting mapping/schema,synthetic gap/null/negative/noninteger target → fail;không sửa bằng guessing.
Không học cleaningthreshold bằng2014/futuretargets;không dùng diagnosticfactors/noise/expected_rate làmfeatures.

{_markdown(DQ)}

DQ-009 cụthể: **FFF/2014B,relative_day=-22,count114 giữnguyên,REVIEW_REQUIRED,causeUNKNOWN**.
428observed/211synthetic flags và threshold9.8956 của peak là **INHERITED_TASK105**, không rerun detector/EDA hoặc tự coi anomalies làerrors.
DQ-002/006/007/008 chỉ inheritedP0A,không content-rescan hoặcclaim đã sửa. Q-004categoryrubric/Q-011business/G4 chưa ký.

## Schema / lineage / reproducibility

{_markdown(hashes)}

Clean metadata gồm:clean_version={CLEAN_VERSION},dataset,lineage(inputpath/inputSHA256/cleanerSHA256/configSHA256/mappingSHA256),
rulelist,9DQdispositions,before/after audit,executionmethod vàruntimeversions. Cácfieldbổsung thuộcmetadataoutputmới,không đổi27columncontract/dictionaryfreeze.
Original observedquarantine/window/provenance vàsyntheticevents/freeze/featurepolicyđược giữ.
cleanerSHA256={lineage["cleaner_sha256"]};configSHA256={lineage["config_sha256"]};mappingSHA256={lineage["mapping_sha256"]}.

Từprojectroot,packages hiệncó,không install/network:

```sh
python3 -B -m src.data.clean --root .
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_clean.py
```

Focused integration fixture chạy pipeline để xuất đúng2Parquet+report;không cần chạyCLI riêng thêm khioutputs/testsđãPASS.
Determinism bytes trên cùngruntime;idempotence trênnội dung. Không hứa byteidentity quaengineversions.
Report không tự nhận testsPASS;suite evidence/hashes protected cuối tạireview-report.
Không Git/cloud/deploy/publish hoặcpostcleaningEDA. **STOP_AFTER_TASK_106.**
"""


def run_pipeline(root: Path) -> dict:
    root = Path(root).resolve()
    mapping_path = root / "docs/metadata/module-domain.md"
    config_path = root / "config/simulation.yaml"
    mapping = mapping_from_document(mapping_path)
    settings = json.loads(config_path.read_text())
    tables = {}
    for kind, relative in INPUTS.items():
        require(sha256(root / relative) == INPUT_HASHES[kind], "frozen input SHA256 mismatch: " + kind)
        tables[kind] = pq.read_table(root / relative)
    sm = app_metadata(tables["synthetic"], "synthetic")
    require(sm["sources"]["observed_sha256"] == INPUT_HASHES["observed"], "observed lineage mismatch")
    require(sm["config_sha256"] == sha256(config_path), "frozen config SHA256 mismatch")
    require(INPUT_HASHES["observed"] in (root / "reports/source-manifest.md").read_text(), "source manifest pin missing")
    lineage = {"cleaner_sha256": sha256(Path(__file__)), "config_sha256": sha256(config_path),
               "mapping_sha256": sha256(mapping_path)}
    cleaned, audits = {}, {}
    for kind, table in tables.items():
        source = {**lineage, "input_path": INPUTS[kind], "input_sha256": INPUT_HASHES[kind]}
        cleaned[kind], audits[kind] = clean_table(table, kind, mapping, settings=settings, lineage=source)
        require(audits[kind]["content_equal"], "approved snapshot unexpectedly needs value/order repair")
    oa, sa = audits["observed"]["after"], audits["synthetic"]["after"]
    require(oa["rows"] == 5951 and len(oa["runs"]) == 22 and oa["target_sum"] == 32548
            and oa["undated_quarantine"] == 45 and oa["quarantine_runs"] == 15, "observed snapshot mismatch")
    require(sa["rows"] == 7672 and sa["courses"] == 7 and sa["dates"] == 1096
            and sa["scenarios"] == 1 and sa["target_sum"] == 62247, "synthetic snapshot mismatch")
    observed = cleaned["observed"].to_pandas()
    peak = observed.loc[observed.code_module.eq("FFF") & observed.code_presentation.eq("2014B")
                        & observed.relative_day.eq(-22), TARGET]
    require(len(peak) == 1 and peak.iloc[0] == 114 and oa["negative_dated_sum"] == 32312, "DQ-009 retention mismatch")
    encoded = {kind: parquet_bytes(table) for kind, table in cleaned.items()}
    # Validate every output in memory before any disk write.
    for kind, data in encoded.items():
        restored = pq.read_table(pa.BufferReader(data))
        require(restored.equals(cleaned[kind], check_metadata=True), "Parquet roundtrip mismatch")
    for kind, data in encoded.items():
        path = root / OUTPUTS[kind]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    output_hashes = {kind: hashlib.sha256(data).hexdigest() for kind, data in encoded.items()}
    for kind in cleaned:
        restored = pq.read_table(root / OUTPUTS[kind])
        require(restored.equals(cleaned[kind], check_metadata=True), "written output mismatch")
    require(all(sha256(root / p) == INPUT_HASHES[k] for k, p in INPUTS.items()), "frozen input changed")
    report = render_report(audits, output_hashes, lineage)
    (root / "reports/cleaning.md").write_text(report)
    return {"clean_version": CLEAN_VERSION, "audits": audits, "output_sha256": output_hashes,
            "lineage": lineage, "evidence": {f"E-{i}": "PASS" for i in range(121, 126)},
            "post_cleaning_eda": "NOT_RUN_TASK107"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        result = run_pipeline(args.root)
    except (ContractError, OSError, ValueError, KeyError) as error:
        parser.exit(1, "TASK-106 FAIL: " + str(error) + "\n")
    print(json.dumps({"version": result["clean_version"], "outputs": result["output_sha256"],
                      "evidence": result["evidence"], "stop": "STOP_AFTER_TASK_106"}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

