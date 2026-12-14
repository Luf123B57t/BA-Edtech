"""FIX-01..06 và integration snapshots; không đọc nội dung VLE/studentInfo."""

import csv
import json
import re
from pathlib import Path
from shutil import copyfile

import pandas as pd
import pyarrow.parquet as pq
import pytest

from src.data.audit import ContractError, RUN_KEY, SCHEMAS, load_sources, read_csv, sha256, validate_tables
from src.data.aggregate import COLUMNS, METADATA_KEY, TARGET, aggregate, lookup_count, metadata, run_pipeline


ROOT = Path(__file__).resolve().parents[1]
AUDIT = (ROOT / "specs/data-audit.md").read_text()


def cells(line):
    return [value.strip() for value in re.split(r"(?<!\\)\|", line)[1:-1]]


def toy_sources(*, undated=False):
    rows = [["AAA", "2013J", str(i), str(day), ""]
            for i, day in enumerate([-2, 0, 0, 2], 1)]
    if undated:
        rows.append(["AAA", "2013J", "5", "", ""])
    return (pd.DataFrame(rows, columns=SCHEMAS["studentRegistration"], dtype="string"),
            pd.DataFrame([["AAA", "2013J", "269"]], columns=SCHEMAS["courses"], dtype="string"))


@pytest.fixture(scope="session")
def raw_integrity_guard(private_inputs):
    paths = [*sorted((ROOT / "archive").glob("*.csv")),
             ROOT / "EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf"]
    assert len(paths) == 8
    before = {str(path.relative_to(ROOT)): sha256(path) for path in paths}
    expected = {}
    for line in AUDIT.splitlines():
        if line.startswith("| `archive/") and re.search(r"`[0-9a-f]{64}`", line):
            values = cells(line)
            expected[values[0].strip("`")] = values[1].strip("`")
        if line.startswith("| PDF, "):
            expected[paths[-1].name] = cells(line)[1].strip("`")
    assert before == expected
    yield
    assert {str(path.relative_to(ROOT)): sha256(path) for path in paths} == before


@pytest.fixture(scope="session")
def sources(raw_integrity_guard):
    return load_sources(ROOT)


@pytest.fixture(scope="session")
def observed(sources):
    return aggregate(sources)


@pytest.fixture(scope="session")
def aggregate_root(tmp_path_factory, raw_integrity_guard):
    staged = tmp_path_factory.mktemp("aggregate")
    for name in ("archive/courses.csv", "archive/studentRegistration.csv",
                 "src/data/audit.py", "src/data/aggregate.py"):
        destination = staged / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT / name, destination)
    return staged


@pytest.fixture(scope="session")
def pipeline_output(aggregate_root):
    return run_pipeline(aggregate_root)


def test_fix01_zero_complete_in_declared_window():
    frame = aggregate(validate_tables(*toy_sources()))
    assert frame["relative_day"].tolist() == [-2, -1, 0, 1, 2]
    assert frame[TARGET].tolist() == [1, 0, 2, 0, 1]
    assert int(frame[TARGET].sum()) == 4
    assert metadata(validate_tables(*toy_sources()))["true_enrollment_demand"] == "UNKNOWN"


def test_fix02_quarantine_without_date_imputation():
    sources = validate_tables(*toy_sources(undated=True))
    frame = aggregate(sources)
    assert sources.metrics["dated_count"] + sources.metrics["undated_count"] == 5
    assert frame[TARGET].sum() == 4
    assert frame["undated_count"].unique().tolist() == [1]
    assert metadata(sources)["undated_quarantine"] == [
        {"code_module": "AAA", "code_presentation": "2013J", "undated_count": 1}
    ]


def test_fix03_unknown_mask_has_different_denominator():
    frame = aggregate(validate_tables(*toy_sources()))
    assert frame["missing_day_mask"].tolist() == [False, True, False, True, False]
    assert frame["unknown_mask_signups"].notna().sum() == 3
    assert frame["unknown_mask_signups"].sum() == 4
    assert len(frame) == 5
    assert lookup_count(frame, "AAA", "2013J", -1) == 0
    assert lookup_count(frame, "AAA", "2013J", -1, unknown_mask=True) is None


def test_fix04_outside_window_is_unknown():
    frame = aggregate(validate_tables(*toy_sources()))
    for day in [-3, 3]:
        assert lookup_count(frame, "AAA", "2013J", day) is None
        assert lookup_count(frame, "AAA", "2013J", day, unknown_mask=True) is None
    assert lookup_count(frame, "ZZZ", "2013J", 0) is None


def test_fix05_real_reconciliation_and_no_row_share(sources, observed):
    m = sources.metrics
    assert m["registration_rows"] == 32593
    assert m["dated_count"] == int(observed[TARGET].sum()) == 32548
    assert m["undated_count"] == 45 and m["undated_run_count"] == 15
    assert m["dated_count"] + m["undated_count"] == m["registration_rows"]
    assert m["window_days"] == len(observed) == 5951
    assert m["active_days"] == 3291 and m["no_record_days"] == 2660
    assert m["no_row_share_percent"] == pytest.approx(44.698370, abs=0.000001)
    assert observed["unknown_mask_signups"].notna().sum() == 3291
    assert observed["unknown_mask_signups"].sum() == 32548


def test_fix06_negative_dates_and_valid_spike_are_preserved(sources, observed):
    m = sources.metrics
    assert (m["negative_count"], m["day_zero_count"], m["positive_count"]) == (32312, 2, 234)
    assert int(observed.loc[observed.relative_day.lt(0), TARGET].sum()) == 32312
    assert (int(observed.relative_day.min()), int(observed.relative_day.max())) == (-322, 167)
    assert m["peak_daily"] == int(observed[TARGET].max()) == 114
    assert observed.loc[observed[TARGET].eq(114), "code_module"].tolist() == ["FFF"]
    assert not any("campaign" in column for column in observed.columns)


def test_snapshot_inventory_and_schema_match_p0a(sources):
    for table, frame in [("studentRegistration", sources.registrations), ("courses", sources.courses)]:
        line = next(line for line in AUDIT.splitlines()
                    if line.startswith(f"| `archive/{table}.csv` |") and "FULL_SCAN" in line)
        values = cells(line)
        assert (ROOT / f"archive/{table}.csv").stat().st_size == int(values[1])
        assert len(frame) == int(values[2]) and len(frame.columns) == int(values[3])
        section = AUDIT.split(f"### {table}\n", 1)[1].split("\n##", 1)[0]
        schema_rows = [cells(line) for line in section.splitlines() if line.startswith("| `")]
        assert list(frame.columns) == [row[0].strip("`") for row in schema_rows]
        for row in schema_rows:
            column = row[0].strip("`")
            assert int(frame[column].isna().sum()) == int(row[2].split(" / ")[0])
            assert int(frame[column].nunique()) == int(row[3])
    assert sources.metrics["unique_student_count"] == 28785
    assert sources.metrics["registration_day_distinct"] == 332
    assert sources.metrics["unregistration_null_count"] == 22521
    assert (sources.metrics["unregistration_day_min"], sources.metrics["unregistration_day_max"]) == (-365, 444)
    assert sources.metrics["unregistration_before_registration"] == 0
    assert sources.metrics["registration_after_presentation_length"] == 0


def test_all_22_run_snapshots_match_p0a(sources):
    expected = {}
    section = AUDIT.split("## Coverage per run", 1)[1].split("## Observed", 1)[0]
    for line in section.splitlines():
        if not re.match(r"^\| [A-Z]{3}/20", line):
            continue
        row = cells(line)
        module, presentation = row[0].split("/")
        known, unknown = map(int, row[1].split(" / "))
        start, end = map(int, row[2].split(".."))
        weeks_span, weeks_active = map(int, row[7].split("/"))
        expected[(module, presentation)] = [known, unknown, start, end, int(row[3]), int(row[4]),
                                          int(row[5].split(" ")[0]), int(row[6]), weeks_span,
                                          weeks_active, int(row[8])]
    assert len(expected) == len(sources.metrics["runs"]) == 22
    fields = ["known_count", "undated_count", "window_start", "window_end", "span_days", "active_days",
              "no_record_days", "longest_gap", "weeks_span", "weeks_active", "peak_daily"]
    for run in sources.metrics["runs"]:
        assert [run[field] for field in fields] == expected[(run["code_module"], run["code_presentation"])]


def test_join_grain_integer_counts_and_window_policy(sources, observed):
    m = sources.metrics
    assert m["courses_rows"] == 22 and m["module_count"] == 7 and m["presentation_code_count"] == 4
    assert m["duplicate_registration_keys"] == m["duplicate_course_keys"] == 0
    assert m["registration_course_orphans"] == 0 and m["registration_join_rows"] == 32593
    assert not observed.duplicated(RUN_KEY + ["relative_day"]).any()
    assert list(observed.columns) == list(COLUMNS)
    assert observed[TARGET].dtype == "int64" and observed[TARGET].ge(0).all()
    assert observed["missing_day_mask"].equals(observed[TARGET].eq(0))
    assert observed["unknown_mask_signups"].isna().equals(observed["missing_day_mask"])
    for _, group in observed.groupby(RUN_KEY):
        start, end = int(group.observation_window_start.iloc[0]), int(group.observation_window_end.iloc[0])
        assert group.relative_day.tolist() == list(range(start, end + 1))
        assert group.undated_count.nunique() == 1


@pytest.mark.parametrize("failure", ["duplicate_reg", "duplicate_courses", "orphan", "null_key",
                                     "bad_date", "float_date", "overflow_date", "bad_length", "extra_column"])
def test_reject_invalid_sources_without_repair(failure):
    reg, courses = toy_sources()
    if failure == "duplicate_reg":
        reg = pd.concat([reg, reg.iloc[[0]]], ignore_index=True)
    elif failure == "duplicate_courses":
        courses = pd.concat([courses, courses], ignore_index=True)
    elif failure == "orphan":
        reg.loc[0, "code_presentation"] = "2014J"
    elif failure == "null_key":
        reg.loc[0, "id_student"] = ""
    elif failure in {"bad_date", "float_date", "overflow_date"}:
        reg.loc[0, "date_registration"] = {"bad_date": "invalid", "float_date": "1.5",
                                           "overflow_date": str(2**70)}[failure]
    elif failure == "bad_length":
        courses.loc[0, "module_presentation_length"] = "0"
    else:
        reg["unexpected"] = "x"
    with pytest.raises(ContractError):
        validate_tables(reg, courses)


@pytest.mark.parametrize("failure", ["header", "width", "nul", "bad_utf8", "bad_csv"])
def test_strict_parser_does_not_silently_coerce(tmp_path, failure):
    path = tmp_path / "fixture.csv"
    reg, _ = toy_sources()
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["bad"] if failure == "header" else SCHEMAS["studentRegistration"])
        writer.writerow(["AAA"] if failure == "width" else reg.iloc[0].tolist())
    if failure == "nul":
        path.write_bytes(path.read_bytes() + b"\x00\n")
    elif failure == "bad_utf8":
        path.write_bytes(path.read_bytes() + b"\xff\n")
    elif failure == "bad_csv":
        path.write_bytes(path.read_bytes() + b'"unterminated')
    with pytest.raises(ContractError):
        read_csv(path, "studentRegistration")


def test_run_without_known_dates_has_no_fabricated_window():
    reg, courses = toy_sources()
    reg["date_registration"] = ""
    sources = validate_tables(reg, courses)
    assert aggregate(sources).empty
    assert sources.metrics["window_days"] == 0
    assert metadata(sources)["observation_window"][0]["window_start"] is None
    assert metadata(sources)["undated_quarantine"][0]["undated_count"] == 4


def test_parquet_roundtrip_metadata_and_no_student_export(sources, observed, pipeline_output, aggregate_root):
    path = aggregate_root / "data/derived/observed-enrollment.parquet"
    table = pq.read_table(path)
    pd.testing.assert_frame_equal(table.to_pandas(), observed)
    contract = json.loads(table.schema.metadata[METADATA_KEY])
    assert contract == metadata(sources)
    assert sum(run["undated_count"] for run in contract["undated_quarantine"]) == 45
    assert contract["source_hashes"] == sources.source_hashes
    assert contract["true_enrollment_demand"] == "UNKNOWN" and contract["time_basis"] == "RELATIVE"
    assert "id_student" not in table.schema.names
    assert not any("date" == column or "demographic" in column for column in table.schema.names)
    assert pipeline_output["sha256"] == sha256(path)
    report = (aggregate_root / "reports/source-manifest.md").read_text()
    assert pipeline_output["sha256"] in report
    for file in ["src/data/audit.py", "src/data/aggregate.py"]:
        assert sha256(ROOT / file) in report


def test_deterministic_pipeline_rerun(pipeline_output, aggregate_root):
    parquet = aggregate_root / "data/derived/observed-enrollment.parquet"
    manifest = aggregate_root / "reports/source-manifest.md"
    before = parquet.read_bytes(), manifest.read_bytes()
    assert run_pipeline(aggregate_root) == pipeline_output
    assert (parquet.read_bytes(), manifest.read_bytes()) == before
