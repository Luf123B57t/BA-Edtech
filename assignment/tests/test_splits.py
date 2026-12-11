"""TASK-202 only; runner copies read-only inputs into a temporary project.

No old suites, model fits, real final-test target reads or workspace outputs.
Evidence digests in AccessLedger tests are synthetic test receipts, not claims
that real models/calibration/diagnostics have completed.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from src.evaluation import splits as sp
from src.features import build as fe

ROOT = Path(__file__).resolve().parents[1]


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


@pytest.fixture(scope="session")
def data():
    return sp.load_design_data(ROOT)


@pytest.fixture(scope="session")
def manifest(data):
    return sp.build_manifest(data)


def fold(horizon=28, stage="tuning", origin=365, category="STEM"):
    return sp.Fold(horizon, stage, origin, category).validate()


def unlock(horizon):
    ledger = sp.AccessLedger(horizon)
    ledger.freeze_recipe(digest("fixture-recipe"), knowledge_cutoff=sp.PROTOCOLS[horizon].freeze)
    ledger.complete_calibration(digest("fixture-calibration-declaration"))
    ledger.unlock_final_test(digest("fixture-diagnostic-declaration"), recipe_digest=digest("fixture-recipe"))
    return ledger


def test_e206_current_plan_matches_without_schedule_retune():
    sp.validate_plan((ROOT / "specs/plan.md").read_text())
    assert sp.H28.tuning == (365, 393, 421)
    assert sp.H28.freeze == 449
    assert list(sp.H28.calibration) == [449, 477, 505, 533, 561, 589, 617, 645, 673,
                                       701, 729, 757, 785, 813, 841, 869, 897, 925]
    assert sp.H28.diagnostic == (871, 899, 927) and sp.H28.test == (955, 983)
    assert sp.H56.tuning == (365, 421, 477) and sp.H56.freeze == 533
    assert sp.H56.calibration == (533, 589, 645, 701, 757, 813, 869)
    assert sp.H56.diagnostic == (843, 899) and sp.H56.test == (955,)


@pytest.mark.parametrize("old,new", [("ở449", "ở448"), ("freeze533", "freeze534"),
                                     ("365/393/421,h28", "365/394/421,h28")])
def test_e206_spec_conflict_is_explicit_not_silent(old, new):
    plan = (ROOT / "specs/plan.md").read_text()
    assert old in plan
    with pytest.raises(sp.SplitError, match="SPEC_CONFLICT"):
        sp.validate_plan(plan.replace(old, new))


def test_e206_all_fold_boundaries_and_shared_category_schedule(manifest):
    assert len(manifest["rows"]) == 78
    for row in manifest["rows"]:
        assert row["train_cutoff"] == row["origin"] < row["target_start"]
        assert row["target_start"] == row["origin"] + 1
        assert row["target_end"] == row["origin"] + row["horizon"] <= 1011
        assert row["train_calendar_rows"] == row["origin"] + 1
        assert row["knowledge_cutoff_utc"] == fe.end_of_day(sp.index_day(row["origin"])).isoformat()
        assert row["embargo_days"] == 0
    windows = {}
    for row in manifest["rows"]:
        windows.setdefault(row["origin_id"], set()).add((row["target_start"], row["target_end"]))
    assert len(windows) == 39 and all(len(v) == 1 for v in windows.values())
    assert manifest["reserve"] == {"start": 1012, "end": 1095, "use": "NOT_USED_FOR_SELECTION"}


@pytest.mark.parametrize("horizon,expected", [(1, 338), (28, 311), (56, 283)])
def test_e206_direct_horizon_label_maturity_purge(horizon, expected):
    result = sp.purge_direct_labels(list(range(27, 366)), horizon, 365)
    assert result.eligible.sum() == expected
    assert result.loc[result.eligible, "label_time_index"].max() == 365
    assert result.loc[~result.eligible, "label_time_index"].gt(365).all()
    assert (~result.eligible).sum() == horizon


def test_e206_embargo_is_one_sided_and_not_a_schedule_change():
    result = sp.purge_direct_labels(list(range(27, 366)), 28, 365, embargo_days=7)
    assert result.eligible.sum() == 304
    assert result.loc[result.eligible, "label_time_index"].max() == 358
    assert sp.H28.tuning == (365, 393, 421)


@pytest.mark.parametrize("origins,horizon,embargo", [([-1], 28, 0), ([1, 1], 28, 0),
                                                     ([1], 0, 0), ([1], 28, -1)])
def test_e206_invalid_direct_samples_fail(origins, horizon, embargo):
    with pytest.raises(sp.SplitError):
        sp.purge_direct_labels(origins, horizon, 365, embargo)


@pytest.mark.parametrize("category", ["STEM", "Social Sciences"])
def test_e206_train_only_preprocessing_and_coldstart(data, category):
    selected = fold(category=category)
    train, excluded = sp.training_partition(data, selected)
    assert len(train) == 338 and len(excluded) == 28
    assert train.date.max() == sp.index_day(365)
    assert train.feature_as_of.max() < sp.index_day(365)
    assert train.date.min() == sp.index_day(28)
    assert excluded.exclusion_reason.eq("COLD_START").all()
    assert excluded.lag_28.isna().all()
    fitted, X, _ = sp.fit_preprocessor(data, selected, scaling="standard")
    assert fitted.fit_rows == 338 and fitted.cutoff == sp.index_day(365)
    assert fitted.categories == (category,)
    assert X.shape == (338, 14) and np.isfinite(X.to_numpy()).all()
    assert fe.TARGET not in X and "expected_rate" not in X
    tree, identity, _ = sp.fit_preprocessor(data, selected, scaling="identity")
    assert np.array_equal(identity[list(fe.NUMERIC)], train[list(fe.NUMERIC)].astype(float))
    assert tree.manifest()["scaling"] == "identity"


def test_e206_missing_one_category_excludes_only_that_scope(data):
    changed = data.copy()
    changed.loc[changed.time_index.eq(100) & changed.published_domain.eq("STEM"), fe.TARGET] = np.nan
    bad = sp.describe_fold(changed, fold())
    good = sp.describe_fold(changed, fold(category="Social Sciences"))
    assert bad["missing_train_labels"] == 1
    assert bad["excluded_reasons"] == ["MISSING_TRAIN_LABEL_NO_IMPUTATION"]
    assert good["eligible_for_current_stage"] and good["training_ready_rows"] == 338
    with pytest.raises(fe.FeatureError, match="Missing/nonfinite target"):
        sp.training_partition(changed, fold())


def test_e206_unknown_schedule_exclusion_and_original_origin_guard(data):
    changed = data.copy()
    changed.loc[changed.published_domain.eq("STEM") & changed.time_index.eq(367), "event_known_at"] = (
        fe.end_of_day(sp.index_day(365)) + pd.Timedelta(days=1))
    row = sp.describe_fold(changed, fold())
    assert "SCHEDULE_UNKNOWN_AT_ORIGINAL_ORIGIN" in row["excluded_reasons"]
    with pytest.raises(fe.FeatureError, match="Schedule unknown at origin"):
        sp.forecast_feature_path(changed, fold(), lambda x: x.lag_7.to_numpy())


@pytest.mark.parametrize("defect", ["gap", "duplicate", "member", "category"])
def test_e206_invalid_calendar_or_membership_fail(data, defect):
    changed = data.copy()
    if defect == "gap":
        changed = changed.drop(changed.index[0])
    elif defect == "duplicate":
        changed = pd.concat([changed, changed.iloc[[0]]], ignore_index=True)
    elif defect == "member":
        changed.loc[0, "member_count"] = 7
    elif defect == "category":
        changed.loc[0, "published_domain"] = "SIM_CAT_01"
    with pytest.raises(sp.SplitError):
        sp.build_manifest(changed)


def test_e213_counts_eligibility_and_no_heldout_actual_dump(manifest):
    assert manifest["fold_count"] == 78 and manifest["origin_protocol_blocks"] == 39
    assert sum(r["eligible_for_current_stage"] for r in manifest["rows"]) == 72
    locked = [r for r in manifest["rows"] if r["stage"] == "test"]
    assert len(locked) == 6
    assert all(r["excluded_reasons"] == ["FINAL_TEST_LOCKED"] for r in locked)
    assert all(r["training_ready_rows"] is None for r in locked)
    forbidden = {fe.TARGET, "y_true", "actual_values", "predictions", "residuals"}
    assert all(not forbidden.intersection(r) for r in manifest["rows"])
    assert manifest["access_execution"]["actual_test_outcome_reads"] == 0
    assert manifest["access_execution"]["semantic_target_read_max_index"] == 927


@pytest.mark.parametrize("horizon,size,nonzero", [(28, 26, 5), (56, 13, 3)])
def test_e213_overlap_matrix_and_nonindependence(manifest, horizon, size, nonzero):
    overlap = manifest["overlap"][f"H{horizon}"]
    matrix = np.asarray(overlap["target_overlap_days_matrix"])
    assert matrix.shape == (size, size) and np.array_equal(matrix, matrix.T)
    assert (matrix.diagonal() == horizon).all()
    assert len(overlap["nonzero_cross_stage_pairs"]) == nonzero
    assert overlap["calibration_diagnostic_overlap_days"] == 82
    assert not overlap["pooling_allowed"]
    ids = overlap["origin_ids"]
    cal = [i for i, label in enumerate(ids) if ":calibration:" in label]
    test = [i for i, label in enumerate(ids) if ":test:" in label]
    assert np.all(matrix[np.ix_(cal, test)] == 0)
    cal_matrix = matrix[np.ix_(cal, cal)]
    assert np.count_nonzero(cal_matrix) == len(cal)  # Only self-window diagonal.
    assert manifest["cross_protocol_test_overlap_days"] == 56
    assert not manifest["cross_protocol_pooling"]


@pytest.mark.parametrize("horizon,origin,count", [(28, 871, 15), (28, 899, 16), (28, 927, 17),
                                                  (28, 955, 18), (56, 843, 5), (56, 899, 6), (56, 955, 7)])
def test_e213_diagnostic_uses_only_mature_calibration_windows(horizon, origin, count):
    eligible = sp.available_calibration_origins(horizon, origin)
    assert len(eligible) == count and all(o + horizon <= origin for o in eligible)


@pytest.mark.parametrize("horizon,category,k,keys,weeks", [(28, "STEM", 18, 504, 72),
    (28, "Social Sciences", 18, 504, 72), (56, "STEM", 7, 392, 56), (56, "Social Sciences", 7, 392, 56)])
def test_e213_aggregate_calibration_geometry_not_residual_claim(horizon, category, k, keys, weeks):
    result = sp.calibration_feasibility(horizon, category)
    assert result["K_candidate_nonoverlap_blocks"] == k
    assert result["candidate_forecast_keys"] == keys and result["candidate_week_windows"] == weeks
    assert result["scope_type"] == "aggregate_series"
    assert result["CALIBRATION_ELIGIBILITY"] == "NOT_ESTABLISHED"
    assert result["n_effective"] is None and result["n_raw_residuals"] is None
    assert result["module_contributors"] in (3, 4) and not result["cross_course_pool_rule_applied"]
    assert (result["K_gate"].startswith("PASS")) == (horizon == 28)
    assert result["power"] == "NOT_ESTIMATED"
    assert result["coverage_ci_status"] == "NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS"


@pytest.mark.parametrize("case", ["cal_before_freeze", "diag_before_cal", "unlock_early", "retune",
                                  "changed_recipe", "selection_reuse", "immature", "cross_protocol"])
def test_e213_access_order_and_final_test_lock_negative(case):
    ledger = sp.AccessLedger(28)
    with pytest.raises(sp.SplitError):
        if case == "cal_before_freeze":
            ledger.authorize(fold(stage="calibration", origin=449), "calibration", 477)
        elif case == "unlock_early":
            ledger.unlock_final_test(digest("fixture-diag"), recipe_digest=digest("fixture-recipe"))
        elif case == "immature":
            ledger.authorize(fold(), "selection", 392)
        else:
            ledger.freeze_recipe(digest("fixture-recipe"), knowledge_cutoff=449)
            if case == "diag_before_cal":
                ledger.authorize(fold(stage="diagnostic", origin=871), "diagnostic", 899)
            elif case == "retune":
                ledger.freeze_recipe(digest("fixture-changed"), knowledge_cutoff=449)
            elif case == "selection_reuse":
                ledger.authorize(fold(stage="calibration", origin=449), "selection", 477)
            elif case == "cross_protocol":
                ledger.authorize(fold(horizon=56, stage="calibration", origin=533), "calibration", 589)
            elif case == "changed_recipe":
                ledger.complete_calibration(digest("fixture-cal"))
                ledger.unlock_final_test(digest("fixture-diag"), recipe_digest=digest("fixture-changed"))


def test_e213_locked_test_rejected_before_any_target_or_file_access(tmp_path):
    final = fold(stage="test", origin=955)
    ledger = sp.AccessLedger(28)
    with pytest.raises(sp.SplitError, match="FINAL_TEST_LOCKED"):
        sp.outcome_labels(object(), final, ledger, purpose="selection", knowledge_cutoff=1011)
    with pytest.raises(sp.SplitError, match="FINAL_TEST_LOCKED"):
        sp.load_design_data(tmp_path, fold=final, ledger=ledger)


@pytest.mark.parametrize("horizon", [28, 56])
def test_e213_valid_declared_access_order_with_fixture_receipts(horizon):
    p = sp.PROTOCOLS[horizon]
    ledger = sp.AccessLedger(horizon)
    ledger.authorize(fold(horizon=horizon), "selection", 365 + horizon)
    ledger.freeze_recipe(digest("fixture-recipe"), knowledge_cutoff=p.freeze)
    ledger.authorize(fold(horizon, "calibration", p.calibration[0]), "calibration", p.calibration[0] + horizon)
    ledger.complete_calibration(digest("fixture-cal"))
    ledger.authorize(fold(horizon, "diagnostic", p.diagnostic[0]), "diagnostic", p.diagnostic[0] + horizon)
    ledger.unlock_final_test(digest("fixture-diag"), recipe_digest=digest("fixture-recipe"))
    ledger.authorize(fold(horizon, "test", 955), "final_evaluation", 955 + horizon)
    assert ledger.phase == "test" and ledger.recipe_digest == digest("fixture-recipe")
    assert [e["event"] for e in ledger.events] == ["OUTCOME_ACCESS_AUTHORIZED", "RECIPE_FREEZE_DECLARED",
        "OUTCOME_ACCESS_AUTHORIZED", "CALIBRATION_COMPLETION_DECLARED", "OUTCOME_ACCESS_AUTHORIZED",
        "FINAL_TEST_UNLOCK_DECLARED", "OUTCOME_ACCESS_AUTHORIZED"]


def test_e213_second_test_refit_uses_only_matured_fixture_history(data):
    # Explicit fixture-only labels, not real held-out outcomes or imputation in production.
    fixture = data.copy()
    fixture[fe.TARGET] = fixture[fe.TARGET].astype(object)
    fixture.loc[fixture.time_index.between(928, 983), fe.TARGET] = 123
    fixture.loc[fixture.time_index.gt(983), fe.TARGET] = "FORBIDDEN_FUTURE_FIXTURE"
    final = fold(stage="test", origin=983)
    with pytest.raises(sp.SplitError, match="FINAL_TEST_LOCKED"):
        sp.training_partition(fixture, final)
    ledger = unlock(28)
    recipe = ledger.recipe_digest
    train, excluded = sp.training_partition(fixture, final, ledger)
    assert len(train) == 956 and len(excluded) == 28
    assert train.date.max() == sp.index_day(983) and ledger.recipe_digest == recipe


def test_e213_target_io_is_bounded_and_metadata_only_after_origin(monkeypatch):
    real = sp.pq.read_table
    reads = []
    def spy(*args, **kwargs):
        reads.append(kwargs.copy())
        return real(*args, **kwargs)
    monkeypatch.setattr(sp.pq, "read_table", spy)
    data = sp.load_design_data(ROOT, fold=fold())
    assert len(reads) == 2
    assert fe.TARGET not in reads[0]["columns"]
    assert reads[1]["filters"] == [("time_index", "<=", 365)]
    assert data.loc[data.time_index.gt(365), fe.TARGET].isna().all()


@pytest.mark.parametrize("horizon", [28, 56])
@pytest.mark.parametrize("poison", [99999999, np.nan, "POISON_FUTURE_LABEL"])
def test_e009_future_poison_preserves_earlier_fold_train_transform_and_stub_path(data, horizon, poison):
    selected = fold(horizon=horizon)
    baseline_row = sp.describe_fold(data, selected)
    fitted, X, _ = sp.fit_preprocessor(data, selected, scaling="standard")
    path = sp.forecast_feature_path(data, selected, lambda batch: batch.lag_7.to_numpy())
    config_hash = fe.sha256(ROOT / "config/simulation.yaml")
    changed = data.copy()
    changed[fe.TARGET] = changed[fe.TARGET].astype(object)
    changed.loc[changed.time_index.gt(365), fe.TARGET] = poison
    actual, changed_X, _ = sp.fit_preprocessor(changed, selected, scaling="standard")
    assert sp.describe_fold(changed, selected) == baseline_row
    assert_frame_equal(changed_X, X)
    assert actual.manifest() == fitted.manifest()
    assert digest(json.dumps(actual.manifest(), sort_keys=True)) == digest(json.dumps(fitted.manifest(), sort_keys=True))
    assert_frame_equal(sp.forecast_feature_path(changed, selected, lambda batch: batch.lag_7.to_numpy()), path)
    assert fe.sha256(ROOT / "config/simulation.yaml") == config_hash
    assert path.history_max_actual_date.eq(sp.index_day(365)).all()


@pytest.mark.parametrize("poison", [99999999, np.nan, "POISON_TEST_LABEL"])
def test_e009_final_test_poison_cannot_change_design_manifest(data, manifest, poison):
    changed = data.copy()
    changed[fe.TARGET] = changed[fe.TARGET].astype(object)
    changed.loc[changed.time_index.ge(956), fe.TARGET] = poison
    assert sp.build_manifest(changed) == manifest


def test_e009_no_model_or_residual_claim_and_metrics_still_deferred(manifest):
    assert manifest["access_execution"]["model_prediction_invariance"] == "NOT_RUN_DEFER_TO_MODEL_TASKS"
    assert manifest["access_execution"]["actual_model_recipe_freeze"] == "NOT_RUN_DEFER_TO_MODEL_TASKS"
    assert manifest["issues"]["FE-CAT-01_metrics_TASK_206"] == "NEEDS_CATEGORY_ADAPTATION"
    assert manifest["issues"]["FE-CAT-02_staffing"].startswith("DEFERRED")


def test_pipeline_temp_deterministic_no_overwrite_and_readonly_inputs(tmp_path):
    guard = [fe.OUTPUT, fe.MANIFEST, "src/features/build.py", "config/simulation.yaml", "specs/plan.md"]
    before = {p: fe.sha256(ROOT / p) for p in guard}
    first, second = tmp_path / "first", tmp_path / "second"
    one = sp.run_pipeline(ROOT, first)
    two = sp.run_pipeline(ROOT, second)
    assert one == two
    for path in sp.OUTPUTS:
        assert (first / path).read_bytes() == (second / path).read_bytes()
    assert before == {p: fe.sha256(ROOT / p) for p in guard}
    with pytest.raises(sp.SplitError, match="overwrite"):
        sp.run_pipeline(ROOT, first)
    assert Path(sp.__file__).resolve().is_relative_to(ROOT)  # Isolated project, not a mixed import.
