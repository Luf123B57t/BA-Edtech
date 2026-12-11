"""Kiểm tra hai nguồn TASK-102; không audit lại các bảng VLE/studentInfo."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd


RUN_KEY = ["code_module", "code_presentation"]
REGISTRATION_KEY = RUN_KEY + ["id_student"]
SCHEMAS = {
    "studentRegistration": REGISTRATION_KEY
    + ["date_registration", "date_unregistration"],
    "courses": RUN_KEY + ["module_presentation_length"],
}


class ContractError(ValueError):
    """Lỗi contract; message chỉ chứa tên field/count, không chứa student rows."""


@dataclass
class AuditedSources:
    registrations: pd.DataFrame
    courses: pd.DataFrame
    source_hashes: dict[str, str]
    metrics: dict


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_csv(path: Path, table: str) -> pd.DataFrame:
    """UTF-8/CSV strict, exact header/width, blank string là null duy nhất."""
    records = []
    try:
        with Path(path).open(encoding="utf-8", errors="strict", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            if next(reader, None) != SCHEMAS[table]:
                raise ContractError(f"{table}: schema/header mismatch")
            for row in reader:
                if len(row) != len(SCHEMAS[table]) or any("\x00" in v for v in row):
                    raise ContractError(f"{table}: invalid row width or NUL byte")
                records.append(row)
    except (UnicodeError, csv.Error):
        raise ContractError(f"{table}: UTF-8/CSV parse error") from None
    return pd.DataFrame(records, columns=SCHEMAS[table], dtype="string")


def _integer_column(frame: pd.DataFrame, column: str, nullable: bool) -> None:
    values = frame[column]
    blank = values.eq("")
    valid = values.str.fullmatch(r"-?(?:0|[1-9][0-9]*)", na=False)
    if not (valid | (blank & nullable)).all():
        raise ContractError(f"{column}: invalid integer/null encoding")
    try:
        frame[column] = values.mask(blank).astype("Int64")
    except (ValueError, OverflowError, TypeError):
        raise ContractError(f"{column}: integer outside Int64 range") from None


def validate_tables(registrations: pd.DataFrame, courses: pd.DataFrame) -> AuditedSources:
    """Valide keys trước M:1 join; không drop duplicates hoặc sửa raw."""
    frames = {}
    for name, source in [("studentRegistration", registrations), ("courses", courses)]:
        if list(source.columns) != SCHEMAS[name]:
            raise ContractError(f"{name}: schema/header mismatch")
        frame = source.copy().astype("string")
        if frame.isna().any().any():
            raise ContractError(f"{name}: use blank strings for source nulls")
        if not frame["code_module"].str.fullmatch(r"[A-Z]{3}").all():
            raise ContractError(f"{name}: invalid module key")
        if not frame["code_presentation"].str.fullmatch(r"20[0-9]{2}[BJ]").all():
            raise ContractError(f"{name}: invalid presentation key")
        key = REGISTRATION_KEY if name == "studentRegistration" else RUN_KEY
        if name == "studentRegistration":
            if not frame["id_student"].str.fullmatch(r"[1-9][0-9]*").all():
                raise ContractError("studentRegistration: invalid student key")
            for column in ["date_registration", "date_unregistration"]:
                _integer_column(frame, column, nullable=True)
        else:
            _integer_column(frame, "module_presentation_length", nullable=False)
            if not frame["module_presentation_length"].gt(0).all():
                raise ContractError("courses: nonpositive presentation length")
        if frame.duplicated(key).any():
            raise ContractError(f"{name}: duplicate composite key")
        frames[name] = frame
    reg, catalog = frames["studentRegistration"], frames["courses"]
    joined = reg.merge(catalog, on=RUN_KEY, how="left", validate="many_to_one", indicator=True)
    orphans = int(joined["_merge"].ne("both").sum())
    if orphans or len(joined) != len(reg):
        raise ContractError(f"registration→courses: {orphans} orphans or row expansion")
    metrics = _profile(reg, catalog, joined)
    return AuditedSources(reg, catalog, {}, metrics)


def _profile(reg: pd.DataFrame, courses: pd.DataFrame, joined: pd.DataFrame) -> dict:
    dates = reg["date_registration"].dropna()
    unreg = reg["date_unregistration"].dropna()
    runs = []
    for key, group in reg.groupby(RUN_KEY, sort=True):
        day_counts = group["date_registration"].dropna().value_counts().sort_index()
        days = [int(day) for day in day_counts.index]
        start, end = (days[0], days[-1]) if days else (None, None)
        span = end - start + 1 if days else 0
        runs.append({
            "code_module": str(key[0]), "code_presentation": str(key[1]),
            "known_count": int(group["date_registration"].notna().sum()),
            "undated_count": int(group["date_registration"].isna().sum()),
            "window_start": start, "window_end": end, "span_days": span,
            "active_days": len(days), "no_record_days": span - len(days),
            "longest_gap": max((b - a - 1 for a, b in zip(days, days[1:])), default=0),
            "weeks_span": end // 7 - start // 7 + 1 if days else 0,
            "weeks_active": len({day // 7 for day in days}),
            "peak_daily": int(day_counts.max()) if days else 0,
        })
    span = sum(run["span_days"] for run in runs)
    active = sum(run["active_days"] for run in runs)
    return {
        "content_audited_tables": ["studentRegistration", "courses"],
        "schemas": SCHEMAS,
        "registration_rows": len(reg), "courses_rows": len(courses),
        "module_count": int(courses["code_module"].nunique()),
        "presentation_code_count": int(courses["code_presentation"].nunique()),
        "unique_student_count": int(reg["id_student"].nunique()),
        "duplicate_registration_keys": 0, "duplicate_course_keys": 0,
        "null_registration_keys": 0, "null_course_keys": 0,
        "registration_join_rows": len(joined), "registration_course_orphans": 0,
        "dated_count": len(dates), "undated_count": int(reg["date_registration"].isna().sum()),
        "undated_run_count": sum(run["undated_count"] > 0 for run in runs),
        "negative_count": int(dates.lt(0).sum()), "day_zero_count": int(dates.eq(0).sum()),
        "positive_count": int(dates.gt(0).sum()),
        "registration_day_distinct": int(dates.nunique()),
        "registration_day_min": int(dates.min()) if len(dates) else None,
        "registration_day_max": int(dates.max()) if len(dates) else None,
        "unregistration_null_count": int(reg["date_unregistration"].isna().sum()),
        "unregistration_day_min": int(unreg.min()) if len(unreg) else None,
        "unregistration_day_max": int(unreg.max()) if len(unreg) else None,
        "unregistration_before_registration": int(
            reg["date_unregistration"].lt(reg["date_registration"]).sum()
        ),
        "registration_after_presentation_length": int(
            joined["date_registration"].gt(joined["module_presentation_length"]).sum()
        ),
        "window_days": span, "active_days": active, "no_record_days": span - active,
        "no_row_share_percent": 100 * (span - active) / span if span else None,
        "peak_daily": max((run["peak_daily"] for run in runs), default=0),
        "runs": runs,
        "inherited_not_recomputed": [
            "studentVle counts/duplicates/joins", "studentInfo/assessments/studentAssessment/vle profiles",
            "cross-table joins except registration→courses", "2013/2014 student overlap",
        ],
    }


def load_sources(root: Path) -> AuditedSources:
    root = Path(root).resolve()
    paths = {name: root / "archive" / f"{name}.csv" for name in SCHEMAS}
    before = {name: sha256(path) for name, path in paths.items()}
    sources = validate_tables(
        read_csv(paths["studentRegistration"], "studentRegistration"),
        read_csv(paths["courses"], "courses"),
    )
    if before != {name: sha256(path) for name, path in paths.items()}:
        raise ContractError("source bytes changed while reading")
    sources.source_hashes = {f"archive/{name}.csv": value for name, value in before.items()}
    return sources


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only TASK-102 audit (two CSVs only)")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    try:
        sources = load_sources(args.root)
    except (ContractError, OSError) as error:
        parser.exit(1, f"TASK-102 audit failed: {error}\n")
    print(json.dumps({"source_hashes": sources.source_hashes, **sources.metrics}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
