"""Focused TASK-106 tests only; no raw parsing/generator/notebook execution."""
from __future__ import annotations

import copy
import json
from pathlib import Path
from shutil import copyfile

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from src.data import clean
from src.data.aggregate import TARGET, lookup_count
from src.data.audit import ContractError, sha256

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def inputs():
    return {k: pq.read_table(ROOT / p) for k, p in clean.INPUTS.items()}


@pytest.fixture(scope="session")
def mapping():
    return clean.mapping_from_document(ROOT / "docs/metadata/module-domain.md")


@pytest.fixture(scope="session")
def settings():
    return json.loads((ROOT / "config/simulation.yaml").read_text())


@pytest.fixture(scope="session")
def cleaned_root(tmp_path_factory):
    staged = tmp_path_factory.mktemp("cleaning")
    for name in (*clean.INPUTS.values(), "config/simulation.yaml",
                 "docs/metadata/module-domain.md", "reports/source-manifest.md"):
        destination = staged / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT / name, destination)
    return staged


@pytest.fixture(scope="session")
def completed(cleaned_root):
    guard_paths = [*clean.INPUTS.values(), *clean.OUTPUTS.values(), "reports/cleaning.md",
                   "config/simulation.yaml", "docs/data-dictionary.md",
                   "notebooks/02_eda.ipynb", "reports/eda.md"]
    before = {p: sha256(ROOT / p) for p in guard_paths}
    with pytest.MonkeyPatch.context() as patch:
        def forbidden(*args, **kwargs):
            raise AssertionError("Raw parsing/aggregate regeneration is outside TASK-106")
        patch.setattr(pd, "read_csv", forbidden)
        patch.setattr("src.data.audit.load_sources", forbidden)
        patch.setattr("src.data.aggregate.run_pipeline", forbidden)
        result = clean.run_pipeline(cleaned_root)
    assert before == {p: sha256(ROOT / p) for p in guard_paths}
    return result


def replace_column(table, name, values, type_=None):
    i = table.column_names.index(name)
    field = table.schema.field(i) if type_ is None else pa.field(name, type_)
    return table.set_column(i, field, pa.array(values, type=field.type, from_pandas=True))


def replace_metadata(table, kind, meta):
    data = dict(table.schema.metadata)
    key = b"oulad_task102" if kind == "observed" else b"oulad_task103"
    data[key] = json.dumps(meta, sort_keys=True).encode()
    return table.replace_schema_metadata(data)


@pytest.fixture
def observed_fixture(inputs):
    def make(undated=0):
        raw = inputs["observed"]
        frame = {"code_module": ["AAA"]*5, "code_presentation": ["2013J"]*5,
                 "relative_day": [-2,-1,0,1,2], TARGET: [1,0,2,0,1],
                 "observation_window_start": [-2]*5, "observation_window_end": [2]*5,
                 "missing_day_mask": [False,True,False,True,False],
                 "unknown_mask_signups": [1,None,2,None,1], "undated_count": [undated]*5}
        table = pa.Table.from_pydict(frame, schema=raw.schema)
        meta = copy.deepcopy(clean.app_metadata(raw, "observed"))
        meta["observation_window"] = [{"code_module":"AAA","code_presentation":"2013J",
                                       "window_start":-2,"window_end":2}]
        meta["undated_quarantine"] = ([{"code_module":"AAA","code_presentation":"2013J",
                                       "undated_count":undated}] if undated else [])
        return replace_metadata(table, "observed", meta)
    return make


@pytest.fixture
def mini_synthetic(inputs, settings):
    raw = inputs["synthetic"]
    frame = raw.to_pandas()
    table = raw.take(pa.array(np.flatnonzero(frame.date.le(pd.Timestamp("2024-01-03")))))
    small_settings = copy.deepcopy(settings)
    small_settings["end_date"] = "2024-01-03"
    assert table.num_rows == 21  # existing aggregate rows, not generator output
    return table, small_settings


def test_fix01_recorded_zeros_preserved(observed_fixture, mapping):
    result, audit = clean.clean_table(observed_fixture(), "observed", mapping)
    frame = result.to_pandas()
    assert frame[TARGET].tolist() == [1,0,2,0,1]
    assert audit["after"]["target_sum"] == 4
    assert clean.app_metadata(result, "observed")["true_enrollment_demand"] == "UNKNOWN"


def test_fix02_undated_quarantine_not_summed_daily(observed_fixture, mapping):
    result, audit = clean.clean_table(observed_fixture(1), "observed", mapping)
    assert audit["after"]["undated_quarantine"] == 1
    assert audit["after"]["target_sum"] + audit["after"]["undated_quarantine"] == 5
    assert result.to_pandas().undated_count.sum() == 5  # WRONG aggregation intentionally contrasted
    assert clean.app_metadata(result, "observed")["undated_quarantine"][0]["undated_count"] == 1


def test_fix03_mask_keeps_three_vs_five_eligible_days(observed_fixture, mapping):
    result, _ = clean.clean_table(observed_fixture(), "observed", mapping)
    frame = result.to_pandas()
    assert frame.unknown_mask_signups.count() == 3 and len(frame) == 5
    assert frame.unknown_mask_signups.sum() == frame[TARGET].sum() == 4
    assert frame.loc[frame.relative_day.isin([-1,1]), "unknown_mask_signups"].isna().all()


def test_fix04_outside_window_remains_unknown(observed_fixture, mapping):
    table, _ = clean.clean_table(observed_fixture(), "observed", mapping)
    frame = table.to_pandas()
    assert lookup_count(frame, "AAA", "2013J", 3) is None
    assert lookup_count(frame, "AAA", "2013J", -3) is None
    assert lookup_count(frame, "AAA", "2013J", -1) == 0
    assert lookup_count(frame, "AAA", "2013J", -1, unknown_mask=True) is None


def test_fix05_real_reconciliation(completed):
    a = completed["audits"]["observed"]["after"]
    assert a["rows"] == 5951 and len(a["runs"]) == 22
    assert a["target_sum"] == 32548 and a["undated_quarantine"] == 45
    assert a["target_sum"] + a["undated_quarantine"] == 32593
    assert a["target_zero_rows"] == 2660
    assert a["target_zero_rows"]/a["rows"] == 2660/5951
    assert sum(r["active_days"] for r in a["runs"]) == 3291
    assert a["quarantine_runs"] == 15


def test_fix06_negative_days_and_dq009_peak_retained(completed):
    frame = pq.read_table(ROOT / clean.OUTPUTS["observed"]).to_pandas()
    peak = frame.loc[frame.code_module.eq("FFF") & frame.code_presentation.eq("2014B")
                     & frame.relative_day.eq(-22)]
    assert len(peak) == 1 and peak[TARGET].iloc[0] == 114
    assert frame.loc[frame.relative_day.lt(0), TARGET].sum() == 32312
    assert (frame.relative_day.min(), frame.relative_day.max()) == (-322,167)


@pytest.mark.parametrize("kind", ["observed","synthetic"])
def test_only_exact_full_row_copies_are_deduplicated(kind, observed_fixture, mini_synthetic, mapping):
    table, config = (observed_fixture(), None) if kind == "observed" else mini_synthetic
    duplicate = pa.concat_tables([table, table.slice(0,1)])
    result, audit = clean.clean_table(duplicate, kind, mapping, settings=config)
    assert audit["before"]["full_duplicate_excess"] == 1
    assert audit["exact_rows_removed"] == 1 and result.num_rows == table.num_rows
    target = TARGET if kind == "observed" else "enrollments"
    assert audit["target_removed_with_exact_copies"] == table[target][0].as_py()
    assert result.equals(table, check_metadata=False)


@pytest.mark.parametrize("kind", ["observed","synthetic"])
def test_conflicting_business_key_fails_without_aggregation(kind, observed_fixture, mini_synthetic, mapping):
    table, config = (observed_fixture(), None) if kind == "observed" else mini_synthetic
    target = TARGET if kind == "observed" else "enrollments"
    extra = replace_column(table.slice(0,1), target, [int(table[target][0].as_py())+1])
    with pytest.raises(ContractError, match="conflicting business key"):
        clean.clean_table(pa.concat_tables([table,extra]), kind, mapping, settings=config)


@pytest.mark.parametrize("case", ["missing","collision","conflicting_collision","domain","source","version","null"])
def test_mapping_missing_collision_and_conflict_fail(case, mapping, observed_fixture):
    broken = mapping.copy()
    if case == "missing":
        broken = broken.iloc[:-1]
    elif case in {"collision","conflicting_collision"}:
        row = broken.iloc[[0]].copy()
        if case == "conflicting_collision": row["published_domain"] = "STEM"
        broken = pd.concat([broken,row],ignore_index=True)
    elif case == "domain": broken.loc[0,"published_domain"] = "STEM"
    elif case == "source": broken.loc[0,"published_domain_source"] = "FABRICATED"
    elif case == "version": broken.loc[0,"mapping_version"] = "WRONG"
    else: broken.loc[0,"published_domain"] = None
    with pytest.raises(ContractError, match="mapping"):
        clean.clean_table(observed_fixture(), "observed", broken)


@pytest.mark.parametrize("kind", ["observed","synthetic"])
def test_unknown_course_label_fails(kind, mapping, observed_fixture, mini_synthetic):
    table, config = (observed_fixture(), None) if kind == "observed" else mini_synthetic
    name = "code_module" if kind == "observed" else "course_code"
    labels = table[name].to_pylist();labels[0] = "ZZZ"
    with pytest.raises(ContractError, match="course label"):
        clean.clean_table(replace_column(table,name,labels), kind, mapping, settings=config)


@pytest.mark.parametrize("field,value", [
    ("published_domain","SIM_CAT_01"), ("published_domain_source","CSV"),
    ("module_domain_mapping_version","UNKNOWN"), ("series_id","COLLISION")])
def test_synthetic_label_and_provenance_conflicts_fail(field,value,mini_synthetic,mapping):
    table, config = mini_synthetic
    values = table[field].to_pylist();values[0] = value
    with pytest.raises(ContractError):
        clean.clean_table(replace_column(table,field,values), "synthetic", mapping, settings=config)


@pytest.mark.parametrize("case", ["one_day","whole_course"])
def test_synthetic_missing_day_or_course_fails_no_fill(case,mini_synthetic,mapping):
    table, config = mini_synthetic
    frame = table.to_pandas()
    indices = list(range(1,table.num_rows)) if case == "one_day" else np.flatnonzero(frame.course_code.ne("AAA"))
    damaged = table.take(pa.array(indices))
    with pytest.raises(ContractError, match="missing day|missing course"):
        clean.clean_table(damaged, "synthetic", mapping, settings=config)


@pytest.mark.parametrize("kind", ["observed","synthetic"])
def test_semantic_nullable_fields_are_not_dropped_or_imputed(kind,observed_fixture,mini_synthetic,mapping):
    table, config = (observed_fixture(), None) if kind == "observed" else mini_synthetic
    output, audit = clean.clean_table(table,kind,mapping,settings=config)
    field = "unknown_mask_signups" if kind == "observed" else "scenario_group"
    assert output[field].null_count == table[field].null_count
    assert output.num_rows == table.num_rows and audit["content_equal"]


@pytest.mark.parametrize("kind", ["observed","synthetic"])
@pytest.mark.parametrize("case", ["negative","fractional","null"])
def test_invalid_nonnegative_integer_target_is_rejected(kind,case,observed_fixture,mini_synthetic,mapping):
    table, config = (observed_fixture(), None) if kind == "observed" else mini_synthetic
    target = TARGET if kind == "observed" else "enrollments"
    values = table[target].to_pylist()
    if case == "fractional":
        values = list(map(float,values));values[0] = 1.5
        damaged = replace_column(table,target,values,pa.float64())
    else:
        values[0] = -1 if case == "negative" else None
        damaged = replace_column(table,target,values)
    with pytest.raises(ContractError):
        clean.clean_table(damaged,kind,mapping,settings=config)


@pytest.mark.parametrize("case", ["grid_gap","wrong_window","zero_mask","unknown_mask","quarantine","presentation"])
def test_observed_policy_mismatch_fails(case,observed_fixture,mapping):
    table = observed_fixture(1)
    if case == "grid_gap":
        table = table.take(pa.array([0,2,3,4]))
    else:
        field, values = {
            "wrong_window": ("observation_window_start",[-3]*5),
            "zero_mask": ("missing_day_mask",[False]*5),
            "unknown_mask": ("unknown_mask_signups",[1,0,2,None,1]),
            "quarantine": ("undated_count",[0]*5),
            "presentation": ("code_presentation",["2013X"]*5),
        }[case]
        table = replace_column(table,field,values)
    with pytest.raises(ContractError):
        clean.clean_table(table,"observed",mapping)


@pytest.mark.parametrize("kind", ["observed","synthetic"])
def test_idempotence_content_and_deterministic_bytes(kind,completed,cleaned_root,mapping,settings):
    saved = pq.read_table(cleaned_root / clean.OUTPUTS[kind])
    again, audit = clean.clean_table(saved,kind,mapping,settings=settings)
    assert saved.equals(again,check_metadata=False)
    assert audit["exact_rows_removed"] == 0
    assert clean.parquet_bytes(saved) == clean.parquet_bytes(saved)
    assert clean.parquet_bytes(saved) == (cleaned_root / clean.OUTPUTS[kind]).read_bytes()


def test_written_schema_lineage_original_metadata_and_no_student_export(completed,cleaned_root,inputs):
    for kind,path in clean.OUTPUTS.items():
        output = pq.read_table(cleaned_root / path)
        original = inputs[kind]
        assert output.schema.remove_metadata().equals(original.schema.remove_metadata())
        assert output.equals(original,check_metadata=False)
        for key,value in original.schema.metadata.items():
            assert output.schema.metadata[key] == value
        meta = json.loads(output.schema.metadata[clean.CLEAN_KEY])
        assert meta["clean_version"] == "TASK106-v1" and meta["dataset"] == kind
        assert meta["lineage"]["input_sha256"] == clean.INPUT_HASHES[kind]
        assert meta["lineage"]["input_path"] == clean.INPUTS[kind]
        assert meta["lineage"]["cleaner_sha256"] == sha256(ROOT / "src/data/clean.py")
        assert len(meta["dq_dispositions"]) == 9 and len(meta["rules"]) == 8
        assert meta["audit"]["content_equal"]
        assert "id_student" not in output.column_names
        assert sha256(cleaned_root / path) == completed["output_sha256"][kind]


def test_before_after_per_run_course_domain_and_dates_conserved(completed):
    for kind,audit in completed["audits"].items():
        assert audit["before"] == audit["after"]
        assert audit["exact_rows_removed"] == audit["target_removed_with_exact_copies"] == 0
        a = audit["after"]
        assert sum(a["by_course"].values()) == sum(a["by_domain"].values()) == a["target_sum"]
    sa = completed["audits"]["synthetic"]["after"]
    assert (sa["rows"],sa["courses"],sa["dates"],sa["target_sum"]) == (7672,7,1096,62247)
    assert sa["date_min"] == "2024-01-01" and sa["date_max"] == "2026-12-31"
    assert sa["nulls"]["scenario_group"] == 7672 and sa["target_zero_rows"] == 2111


def test_nine_dq_dispositions_and_scoped_e121_e125_report(completed,cleaned_root):
    assert {x["id"] for x in clean.DQ} == {f"DQ-{i:03d}" for i in range(1,10)}
    assert all(set(x)=={"id","evidence","action","effect","status","limitation"} for x in clean.DQ)
    status = {x["id"]:x["status"] for x in clean.DQ}
    assert all(status[k]=="OUT_OF_SCOPE/DEFERRED" for k in ["DQ-002","DQ-006","DQ-007"])
    assert status["DQ-008"] == "DEFERRED_TASK202" and status["DQ-009"] == "REVIEW_REQUIRED"
    assert completed["evidence"] == {f"E-{i}":"PASS" for i in range(121,126)}
    assert completed["post_cleaning_eda"] == "NOT_RUN_TASK107"
    report = (cleaned_root / "reports/cleaning.md").read_text()
    for text in ["FR-027", "PLANNED", "TASK-107", "45run-level", "before", "after",
                 "REVIEW_REQUIRED", "FFF/2014B", "relative_day=-22", "STOP_AFTER_TASK_106"]:
        assert text in report


@pytest.mark.parametrize("tamper", ["observed","config"])
def test_hash_mismatch_stops_before_any_cleaned_write(tmp_path,tamper):
    paths = list(clean.INPUTS.values()) + ["config/simulation.yaml","docs/metadata/module-domain.md",
                                          "reports/source-manifest.md"]
    for relative in paths:
        dest = tmp_path / relative
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes((ROOT / relative).read_bytes())
    path = tmp_path / (clean.INPUTS["observed"] if tamper=="observed" else "config/simulation.yaml")
    path.write_bytes(path.read_bytes()+b" ")
    with pytest.raises(ContractError,match="SHA256 mismatch"):
        clean.run_pipeline(tmp_path)
    assert not any((tmp_path/p).exists() for p in clean.OUTPUTS.values())
    assert not (tmp_path/"reports/cleaning.md").exists()

