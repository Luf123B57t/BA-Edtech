"""Aggregate recorded-known-date signups; không suy true demand/calendar thật."""

from __future__ import annotations

import argparse
import json
import platform
from pathlib import Path

import pandas as pd

from src.data.audit import AuditedSources, ContractError, RUN_KEY, load_sources, sha256


TARGET = "recorded_known_date_signups"
COLUMNS = {
    "code_module": "string", "code_presentation": "string", "relative_day": "int64",
    TARGET: "int64", "observation_window_start": "int64", "observation_window_end": "int64",
    "missing_day_mask": "bool", "unknown_mask_signups": "Int64", "undated_count": "int64",
}
METADATA_KEY = b"oulad_task102"


def aggregate(sources: AuditedSources) -> pd.DataFrame:
    """Zero-complete đúng W của từng run; undated chỉ là aggregate metadata."""
    dated = sources.registrations.dropna(subset=["date_registration"])
    counts = dated.groupby(RUN_KEY + ["date_registration"], sort=True).size()
    records = []
    for run in sources.metrics["runs"]:
        if run["window_start"] is None:
            continue  # Không fabricate W cho run chỉ có undated registrations.
        for day in range(run["window_start"], run["window_end"] + 1):
            count = int(counts.get((run["code_module"], run["code_presentation"], day), 0))
            records.append({
                "code_module": run["code_module"], "code_presentation": run["code_presentation"],
                "relative_day": day, TARGET: count,
                "observation_window_start": run["window_start"],
                "observation_window_end": run["window_end"],
                "missing_day_mask": count == 0,
                "unknown_mask_signups": count if count else pd.NA,
                "undated_count": run["undated_count"],
            })
    frame = pd.DataFrame(records, columns=COLUMNS).astype(COLUMNS)
    if int(frame[TARGET].sum()) != sources.metrics["dated_count"]:
        raise ContractError("aggregate count reconciliation failed")
    if len(frame) != sources.metrics["window_days"]:
        raise ContractError("observation window reconciliation failed")
    return frame


def lookup_count(frame: pd.DataFrame, module: str, presentation: str, day: int,
                 *, unknown_mask: bool = False) -> int | None:
    """None = UNKNOWN/OUT_OF_WINDOW; ngoài W không trả fabricated zero."""
    row = frame.loc[
        frame["code_module"].eq(module) & frame["code_presentation"].eq(presentation)
        & frame["relative_day"].eq(day)
    ]
    if row.empty:
        return None
    value = row.iloc[0]["unknown_mask_signups" if unknown_mask else TARGET]
    return None if pd.isna(value) else int(value)


def metadata(sources: AuditedSources) -> dict:
    return {
        "contract_version": "TASK102-v1", "estimand": TARGET, "time_basis": "RELATIVE",
        "provenance": "DERIVED_FROM_OBSERVED", "source_hashes": sources.source_hashes,
        "zero_policy": "A-009_ZERO_COMPLETE_ONLY_WITHIN_W_RUN",
        "coverage_assumption": "Fixed snapshot is the complete list of dated records under study; not platform demand",
        "true_enrollment_demand": "UNKNOWN", "window_use": "RETROSPECTIVE_SUPPORT_NOT_FUTURE_FEATURE",
        "observation_window": [
            {key: run[key] for key in ("code_module", "code_presentation", "window_start", "window_end")}
            for run in sources.metrics["runs"]
        ],
        "undated_quarantine": [
            {key: run[key] for key in ("code_module", "code_presentation", "undated_count")}
            for run in sources.metrics["runs"] if run["undated_count"]
        ],
        "field_provenance": {
            "code_module": "OBSERVED_CODE", "code_presentation": "OBSERVED_CODE",
            "relative_day": "DERIVED_RELATIVE_INDEX", TARGET: "DERIVED_COUNT",
            "observation_window_start": "DERIVED_FROM_DATED_SNAPSHOT",
            "observation_window_end": "DERIVED_FROM_DATED_SNAPSHOT",
            "missing_day_mask": "DERIVED_NO_RECORD_SENSITIVITY_MASK_NOT_MEASURED_MISSINGNESS",
            "unknown_mask_signups": "DERIVED_SENSITIVITY_A-009",
            "undated_count": "DERIVED_RUN_LEVEL_QUARANTINE_COUNT_NOT_ADDITIVE_ACROSS_DAYS",
        },
    }


def parquet_bytes(frame: pd.DataFrame, contract: dict) -> bytes:
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError:
        raise ContractError("DEPENDENCY_BLOCKER: pyarrow Parquet engine required; do not install/fallback") from None
    table = pa.Table.from_pandas(frame, preserve_index=False)
    table = table.replace_schema_metadata({
        **(table.schema.metadata or {}),
        METADATA_KEY: json.dumps(contract, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(),
    })
    buffer = pa.BufferOutputStream()
    pq.write_table(table, buffer, compression="snappy", version="2.6")
    return buffer.getvalue().to_pybytes()


def run_pipeline(root: Path) -> dict:
    """Chỉ ghi hai output TASK-102 cố định, không ghi raw hoặc output student-level."""
    import pyarrow

    root = Path(root).resolve()
    output = root / "data/derived/observed-enrollment.parquet"
    manifest = root / "reports/source-manifest.md"
    for path in (output, manifest):
        if path.resolve() != path:
            raise ContractError("output path must not traverse symlinks")
    sources = load_sources(root)
    frame = aggregate(sources)
    payload = parquet_bytes(frame, metadata(sources))
    # Check input bytes again before publishing the derived artifact.
    if any(sha256(root / path) != digest for path, digest in sources.source_hashes.items()):
        raise ContractError("source bytes changed before output")
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(payload)
    import hashlib

    output_hash = hashlib.sha256(payload).hexdigest()
    source_rows = "\n".join(f"| {path} | {digest} |" for path, digest in sorted(sources.source_hashes.items()))
    code_rows = "\n".join(
        f"| {path} | {sha256(root / path)} |"
        for path in ["src/data/audit.py", "src/data/aggregate.py"]
    )
    quarantine = "\n".join(
        f"| {r['code_module']} | {r['code_presentation']} | {r['undated_count']} |"
        for r in sources.metrics["runs"] if r["undated_count"]
    )
    manifest.write_text(
        "# TASK-102 — Source manifest\n\n"
        "Artifact do AI tạo theo quyền user ngày2026-11-17; không phải instructor approval hoặc student-authored claim.\n\n"
        "## Inputs và SHA256\n\n| Source | SHA256 |\n|---|---|\n" + source_rows
        + "\n\nNội dung chỉ audit hai bảng trên; không đọc studentInfo/studentVle để tính signup. "
        "Hashes cũ của các bảng khác/PDF ở [P0A manifest](../specs/data-audit.md#inventory-và-integrity); "
        "kiểm bảo toàn8nguồn qua tests, không re-audit VLE rows.\n\n"
        "## Artifact và reconciliation\n\n"
        f"- Input registrations={sources.metrics['registration_rows']}; dated={sources.metrics['dated_count']}; undated={sources.metrics['undated_count']}.\n"
        f"- Output daily rows={len(frame)}; sum recorded_known_date_signups={int(frame[TARGET].sum())}; "
        f"active days={sources.metrics['active_days']}; no-record days={sources.metrics['no_record_days']}.\n"
        f"- Join rows={sources.metrics['registration_join_rows']}; orphans=0; duplicate composite keys=0; "
        f"negative dates={sources.metrics['negative_count']}, day0={sources.metrics['day_zero_count']}, positive={sources.metrics['positive_count']}.\n"
        f"- Peak daily={sources.metrics['peak_daily']}: diagnostic flag REVIEW_DQ-009, chưa kết luận lỗi/campaign; không drop hoặc cap.\n"
        f"- [Parquet](../data/derived/observed-enrollment.parquet): SHA256={output_hash}.\n"
        "- Metadata key=oulad_task102: relative time, W_run, A-009 zero policy/coverage assumption, per-run quarantine, field lineage và2source hashes. "
        "Zero trong W chỉ là recorded signups; true demand UNKNOWN. No student IDs/demographics/rows hoặc actual calendar.\n\n"
        "## Quarantine tổng hợp — không gán ngày\n\n| Module | Presentation | Undated registrations |\n|---|---|---:|\n"
        + quarantine + f"\n\nTổng quarantine={sources.metrics['undated_count']}. "
        "undated_count lặp theo ngày trong Parquet là thuộc tính run, không cộng dọc daily rows.\n\n"
        "## Code và environment\n\n| Source code | SHA256 |\n|---|---|\n" + code_rows
        + f"\n\nPython={platform.python_version()}; pandas={pd.__version__}; pyarrow={pyarrow.__version__}. "
        "Không có random/synthetic hoặc wall-clock field trong output; deterministic với cùng input/code/environment.\n\n"
        "## Phạm vi evidence\n\n"
        "Đã đo lại registration/courses schemas, key uniqueness, registration→courses M:1, dates/counts và22run windows/coverage. "
        "Các metrics studentVle duplicate/clicks, profiles5bảng còn lại, joins khác và cross-year student overlap chỉ kế thừa P0A, không tái đo.\n\n"
        "Tests/runtime evidence riêng tại [review TASK-102](../specs/review-report.md#task-102--kết-quả-thực-chạy). "
        "Manifest do pipeline tạo không tự chứng nhận tests PASS.\n\n"
        "Nguồn attribution: Kuzilek, Hlosta & Zdrahal(2017), [OULAD paper](https://doi.org/10.1038/sdata.2017.171), "
        "[UCI dataset](https://doi.org/10.24432/C5KK69), [CC BY4.0](https://creativecommons.org/licenses/by/4.0/). "
        "License upstream đã verify ở P0A/spec; local mirror/version identity chưa verified. Change notice: "
        "aggregate relative-day counts, zero-complete dưới A-009 và quarantine aggregate; không sửa raw. "
        "Privacy/publication/GitHub/cloud chưa được phê duyệt.\n",
        encoding="utf-8",
    )
    return {"rows": len(frame), "dated": int(frame[TARGET].sum()),
            "undated": sources.metrics["undated_count"], "sha256": output_hash}


def main() -> int:
    parser = argparse.ArgumentParser(description="Build only TASK-102 observed aggregate + manifest")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    try:
        result = run_pipeline(args.root)
    except ImportError:
        parser.exit(1, "DEPENDENCY_BLOCKER: existing pandas/pyarrow required; do not install/fallback\n")
    except (ContractError, OSError) as error:
        parser.exit(1, f"TASK-102 pipeline failed: {error}\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
