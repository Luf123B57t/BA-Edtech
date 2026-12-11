"""TASK-107 parity regression; reads the approved workspace, writes only optional temp result."""
from pathlib import Path
import hashlib
import json
import os

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from scripts.m1_postclean_verify import compare_tables, verify

ROOT = Path(os.environ.get("TASK107_REVIEW_ROOT", Path(__file__).resolve().parents[1])).resolve()


@pytest.fixture(scope="session")
def verification():
    guarded = ["notebooks/02_eda.ipynb","reports/eda.md","config/simulation.yaml",
               "src/data/clean.py","tests/test_clean.py","reports/cleaning.md"]
    guarded += [f"data/{folder}/{kind}-enrollment{suffix}.parquet"
                for folder,suffix in [("derived",""),("processed","-clean")]
                for kind in ["observed","synthetic"]]
    guarded += [str(p.relative_to(ROOT)) for p in sorted((ROOT/"reports/figures/eda").glob("*.png"))]
    digest = lambda p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    before = {p:digest(p) for p in guarded}
    result = verify(ROOT)  # one real post-clean EDA computation, reused by all parity cases
    assert before == {p:digest(p) for p in guarded}
    output = os.environ.get("TASK107_RESULT_PATH")
    if output:
        Path(output).write_text(json.dumps(result,ensure_ascii=False))
    return result


@pytest.mark.parametrize("kind", ["observed","synthetic"])
def test_all_columns_key_aligned_null_aware_parity(kind,verification):
    rows=[r for r in verification["column_differences"] if r["dataset"]==kind]
    assert len(rows)==(9 if kind=="observed" else 27)
    assert all(r["different_values"]==r["null_transitions"]==0 for r in rows)
    assert all(r["pre_nulls"]==r["post_nulls"] for r in rows)


@pytest.mark.parametrize("evidence", [f"E-{i}" for i in range(115,121)])
def test_six_postclean_eda_branches_against_executed_snapshots(evidence,verification):
    assert verification["branches"][evidence]=="PASS"
    metrics=[m for m in verification["metrics"] if m["branch"]==evidence]
    assert metrics and all(m["verdict"]=="PASS" for m in metrics)
    assert verification["calculation_cells"]==7 and verification["plot_cells_executed"]==0


def test_full_flag_sets_and_group_snapshots(verification):
    comparisons={r["snapshot"]:r for r in verification["snapshot_comparisons"]}
    assert comparisons["complete ospikes flag set"]["rows"]==428
    assert comparisons["complete sspikes flag set"]["rows"]==211
    assert comparisons["module_summary"]["rows"]==7
    assert comparisons["bj_summary"]["rows"]==4
    assert all(r["verdict"]=="PASS" for r in comparisons.values())


def test_invariants_and_freeze_without_retuning(verification):
    assert verification["FR-027"]=="PASS" and verification["runs"]==22
    assert verification["quarantine"]==45 and verification["negative_dated"]==32312
    assert verification["observed_active"]==3291 and verification["observed_recorded_zero"]==2660
    assert verification["pairs"]["observed"]["total"]==32548
    assert verification["pairs"]["synthetic"]["total"]==62247
    assert verification["dq009"]["relative_day"]==-22 and verification["dq009"]["value"]==114
    assert verification["dq009"]["status"]=="REVIEW_REQUIRED"
    assert verification["lineage_checks"]["training_runs"]==9
    assert verification["lineage_checks"]["training_dated"]==13511
    assert verification["lineage_checks"]["CCC_fallback"]
    assert verification["new_data_outputs"]==0


def test_row_order_is_not_treated_as_value_change():
    table=pq.read_table(ROOT/"data/derived/observed-enrollment.parquet").slice(0,8)
    reversed_table=table.take(pa.array(list(reversed(range(8)))))
    assert all(r["different_values"]==0 for r in compare_tables(table,reversed_table,"observed"))


@pytest.mark.parametrize("case", ["target","mask_null"])
def test_actual_value_and_null_changes_are_detected(case):
    table=pq.read_table(ROOT/"data/derived/observed-enrollment.parquet")
    frame=table.to_pandas()
    # Pick an active row; do not write any source or output.
    row=int(frame.index[frame.recorded_known_date_signups.gt(0)][0])
    field="recorded_known_date_signups" if case=="target" else "unknown_mask_signups"
    values=table[field].to_pylist()
    values[row]=values[row]+1 if case=="target" else None
    index=table.column_names.index(field)
    changed=table.set_column(index,table.schema.field(index),
                             pa.array(values,type=table.schema.field(index).type,from_pandas=True))
    results={r["column"]:r for r in compare_tables(table,changed,"observed")}
    assert results[field]["different_values"]==1
    if case=="mask_null":
        assert results[field]["null_transitions"]==1


@pytest.mark.parametrize("case", ["duplicate_key","missing_key"])
def test_key_collisions_and_key_set_changes_fail(case):
    table=pq.read_table(ROOT/"data/derived/observed-enrollment.parquet").slice(0,8)
    changed=pa.concat_tables([table,table.slice(0,1)]) if case=="duplicate_key" else table.slice(1)
    with pytest.raises(AssertionError,match="business key"):
        compare_tables(table,changed,"observed")

