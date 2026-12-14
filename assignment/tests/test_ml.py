"""TASK-205 tests. Full suite includes real-data runs: USER executes it.

Preparation executes only explicitly named tiny synthetic smoke/guard cases.
Session full-run fixture is lazy and never used by those smoke cases.
"""
from pathlib import Path
import json

import numpy as np
import pandas as pd
import pytest

from src.models import ml
from src.models import baselines as bs
from src.features import build as fe
from src.evaluation import splits as sp
from scripts import run_task205_ml as runner
from scripts.stage_research import stage_research

ROOT = Path(__file__).resolve().parents[1]


def toy(n=122):
    index = np.arange(n, dtype=np.int64)
    data = pd.DataFrame({"scenario_id": "SIM_42_MAIN", "published_domain": "STEM",
                         "date": pd.date_range(sp.ANCHOR, periods=n), "time_index": index,
                         "event_known_at": pd.Timestamp("2023-01-01", tz="UTC"),
                         fe.TARGET: 5 + index % 7 + index // 17, "member_count": 4})
    for flag in fe.FLAGS:
        data[flag] = np.zeros(n, dtype=np.int64)
    data["event_known_at"] = data.event_known_at.astype("datetime64[ns, UTC]")
    return data


def test_recipe_contract_no_training():
    config = ml.recipe()
    assert config["params"]["early_stopping"] is False
    assert config["params"]["random_state"] == 42
    assert config["preprocessing"] == "identity_tree_train_only"
    assert set(config["features"]) == set(fe.NUMERIC)
    assert not {"expected_rate", "noise_component", fe.TARGET}.intersection(config["features"])
    config["params"]["random_state"] = 99
    assert ml.recipe()["params"]["random_state"] == 42


def test_tiny_synthetic_smoke():
    # Two32-row fits/three forecast steps; no real workspace data or fixed folds.
    data = toy(63)
    first = ml.fit_history(data, origin=sp.index_day(59), horizon=3)
    changed = data.copy()
    changed[fe.TARGET] = changed[fe.TARGET].astype(object)
    changed.loc[changed.time_index.gt(59), fe.TARGET] = "POISON_FUTURE"
    second = ml.fit_history(changed, origin=sp.index_day(59), horizon=3)
    assert first["ml_success"] and second["ml_success"]
    assert first["model_state"] == {"n_iter": 80, "n_features": 14}
    assert first["training"]["training_rows"] == 32 and first["training"]["cold_start_rows"] == 28
    assert first["training"]["preprocessor"]["fit_cutoff"] == "2024-02-29"
    assert ml.semantic_view(first) == ml.semantic_view(second)
    assert first["runtime_seconds"] > 0
    assert len(first["forecast"]["rows"]) == 3
    assert first["forecast"]["schema"] == ml.SCHEMA
    assert all(np.isfinite(p["prediction"]) and p["prediction"] >= 0 for p in first["forecast"]["rows"])


def test_tiny_recursive_state_smoke():
    batches = []
    def predict(batch):
        batches.append(batch.copy())
        return np.array([101. + len(batches)-1])
    data = toy(68)
    path = fe.recursive_feature_path(data, sp.index_day(59), 8, predict)
    assert batches[0].lag_1.iloc[0] == data.loc[59, fe.TARGET]
    assert batches[1].lag_1.iloc[0] == 101
    assert batches[7].lag_7.iloc[0] == 101
    assert batches[1].rolling_mean_7.iloc[0] == pytest.approx(np.mean([*data.loc[54:59, fe.TARGET], 101]))
    assert path.history_max_actual_date.eq(sp.index_day(59)).all()


def test_cpu_limit_context_restores_environment(monkeypatch):
    import os
    monkeypatch.setenv("LOKY_MAX_CPU_COUNT", "7")
    with pytest.raises(RuntimeError):
        with ml.single_thread_runtime():
            assert os.environ["LOKY_MAX_CPU_COUNT"] == "1"
            raise RuntimeError("Injected failure")
    assert os.environ["LOKY_MAX_CPU_COUNT"] == "7"


@pytest.mark.parametrize("selected", [sp.Fold(28, "test", 955, "STEM"),
                                      sp.Fold(28, "test", 983, "Social Sciences"),
                                      sp.Fold(56, "test", 955, "STEM")])
def test_final_test_guard_before_data(selected):
    with pytest.raises(ml.MLError, match="FINAL_TEST_LOCKED"):
        ml.fit_fold(object(), selected)


def test_training_cutoff_lags_rolling_and_train_only_encoding():
    data = toy()
    transform, X, y, state = ml.prepare_history(data, origin=sp.index_day(59), horizon=28)
    assert len(X) == len(y) == 32 and X.lag_28.iloc[0] == data.loc[0, fe.TARGET]
    assert X.lag_1.iloc[-1] == data.loc[58, fe.TARGET]
    assert X.rolling_mean_7.iloc[-1] == pytest.approx(data.loc[52:58, fe.TARGET].mean())
    assert y[-1] == data.loc[59, fe.TARGET]
    assert state["training_date_max"] == sp.index_day(59).isoformat()
    assert state["training_feature_as_of_max"] == sp.index_day(58).isoformat()
    assert transform.categories == ("STEM",) and transform.fit_rows == 32
    assert fe.TARGET not in X and "expected_rate" not in X


@pytest.mark.parametrize("defect", ["schema", "gap", "duplicate", "negative", "missing", "nonfinite", "fractional",
                                    "bool", "date_dtype", "index", "category", "scenario", "schedule", "flag"])
def test_bad_inputs_never_fit(defect, monkeypatch):
    data = toy()
    if defect == "schema":
        data = data.drop(columns=fe.TARGET)
    elif defect == "gap":
        data = data.drop(20)
    elif defect == "duplicate":
        data = pd.concat([data, data.iloc[[20]]])
    elif defect in ("negative", "missing", "nonfinite", "fractional", "bool"):
        data[fe.TARGET] = data[fe.TARGET].astype(object)
        data.loc[20, fe.TARGET] = {"negative": -1, "missing": None, "nonfinite": np.inf,
                                   "fractional": 0.5, "bool": True}[defect]
    elif defect == "date_dtype":
        data["date"] = data.date.astype(str)
    elif defect == "index":
        data.loc[20, "time_index"] = 21
    elif defect == "category":
        data.loc[20, "published_domain"] = "Social Sciences"
    elif defect == "scenario":
        data.loc[20, "scenario_id"] = "SIM_43_VARIANT"
    elif defect == "schedule":
        data.loc[60, "event_known_at"] = fe.end_of_day(sp.index_day(60))
    else:
        data.loc[20, "campaign_flag"] = 2
    def forbidden(*args, **kwargs):
        raise AssertionError("Bad input reached fit")
    monkeypatch.setattr(ml, "HistGradientBoostingRegressor", forbidden)
    with pytest.raises(ml.MLError):
        ml.fit_history(data, origin=sp.index_day(59), horizon=28)


@pytest.mark.parametrize("horizon", [0, -1, 57, True, 28.0])
def test_invalid_horizon(horizon):
    with pytest.raises(ml.MLError, match="Horizon"):
        ml.prepare_history(toy(), origin=sp.index_day(59), horizon=horizon)


def test_insufficient_history_and_unknown_historical_plan_count():
    with pytest.raises(ml.MLError, match="Insufficient"):
        ml.prepare_history(toy(), origin=sp.index_day(58), horizon=28)
    data = toy()
    data.loc[45, "event_known_at"] = fe.end_of_day(sp.index_day(46))
    _, _, _, state = ml.prepare_history(data, origin=sp.index_day(60), horizon=28)
    assert state["unknown_schedule_rows"] == 1 and state["training_rows"] == 32


def test_diagnostic_columns_ignored():
    data = toy()
    one = ml.prepare_history(data, origin=sp.index_day(59), horizon=28)[3]
    for field in ("expected_rate", "noise_component", "trend_factor"):
        data[field] = "FORBIDDEN"
    two = ml.prepare_history(data, origin=sp.index_day(59), horizon=28)[3]
    assert one == two


def test_fit_failure_is_not_success_or_fallback(monkeypatch):
    class FailedModel:
        def __init__(self, **kwargs):
            pass
        def fit(self, X, y):
            raise RuntimeError("Injected ML fit failure")
    monkeypatch.setattr(ml, "HistGradientBoostingRegressor", FailedModel)
    result = ml.fit_history(toy(), origin=sp.index_day(59), horizon=28)
    assert result["fit_status"] == "MODEL_FIT_FAILED" and not result["ml_success"]
    assert result["failure_phase"] == "FIT" and not result["fit_completed"]
    assert result["forecast"] is None and result["fallback"] is None
    assert result["error"]["message"] == "Injected ML fit failure"


def test_adapter_recursion_and_nonnegative_policy(monkeypatch):
    class ProbeModel:
        def __init__(self, **kwargs):
            self.params = kwargs
        def fit(self, X, y):
            self.n_iter_, self.n_features_in_ = 80, X.shape[1]
            return self
        def get_params(self):
            return self.params
        def predict(self, X):
            return X.lag_1.to_numpy() + 1
    monkeypatch.setattr(ml, "HistGradientBoostingRegressor", ProbeModel)
    data = toy()
    result = ml.fit_history(data, origin=sp.index_day(59), horizon=3)
    assert result["ml_success"]
    assert [r["prediction"] for r in result["forecast"]["rows"]] == [data.loc[59, fe.TARGET]+h for h in (1, 2, 3)]


def test_dry_run_writes_nothing_and_does_not_fit(tmp_path, monkeypatch):
    checked = {"status": "DRY_RUN_PASS_NO_TRAINING", "protected_pins": {}, "folds": 78,
               "planned_non_test_fits": 72, "final_test_locked": 6, "planned_predictions": 2688,
               "semantic_target_reads": 0, "recipe_sha256": bs.fingerprint(ml.recipe()), "runtime_versions": {}}
    monkeypatch.setattr(ml, "preflight", lambda root: checked)
    def forbidden(*args, **kwargs):
        raise AssertionError("Dry-run reached ML fit")
    monkeypatch.setattr(ml, "HistGradientBoostingRegressor", forbidden)
    result = runner.dry_run(tmp_path, runner.output_paths(tmp_path), ml)
    assert result["planned_non_test_fits"] == 72 and list(tmp_path.iterdir()) == []


def test_output_guards_only_replace_exact_prepared_report(tmp_path):
    paths = runner.output_paths(tmp_path)
    paths["directory"].mkdir()
    paths["report"].write_text(ml.prepared_report())
    runner.check_destinations(paths, ml)
    paths["report"].write_text("USER CHANGED REPORT")
    with pytest.raises(ml.MLError, match="overwrite"):
        runner.check_destinations(paths, ml)
    paths["report"].write_text(ml.prepared_report())
    paths["manifest"].write_text("existing")
    with pytest.raises(ml.MLError, match="overwrite"):
        runner.check_destinations(paths, ml)


@pytest.fixture(scope="session")
def real_data():
    return sp.load_design_data(ROOT)


@pytest.mark.parametrize("horizon", [28, 56])
@pytest.mark.parametrize("category", ["STEM", "Social Sciences"])
def test_real_fold_future_category_and_row_order_invariance(real_data, horizon, category):
    selected = sp.Fold(horizon, "tuning", 365, category)
    one = ml.fit_fold(real_data, selected)
    changed = real_data.copy()
    changed[fe.TARGET] = changed[fe.TARGET].astype(object)
    changed.loc[changed.time_index.gt(365) | changed.published_domain.ne(category), fe.TARGET] = "POISON"
    two = ml.fit_fold(changed.sample(frac=1, random_state=7), selected)
    assert one["ml_success"] and two["ml_success"]
    assert ml.semantic_view(one) == ml.semantic_view(two)


@pytest.fixture(scope="session")
def user_full_runs(tmp_path_factory, private_inputs):
    # USER ONLY:144real fits/two complete temporary replays, shared by full tests.
    directory = tmp_path_factory.mktemp("task205-full-user")
    source = stage_research(ROOT, directory / "inputs", phase="ml")
    def forbidden(*args, **kwargs):
        raise AssertionError("Outcome access/test unlock forbidden")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(sp, "outcome_labels", forbidden)
        patch.setattr(sp.AccessLedger, "unlock_final_test", forbidden)
        first, code1 = runner.run(source, runner.output_paths(source, directory/"one"), ml)
        second, code2 = runner.run(source, runner.output_paths(source, directory/"two"), ml)
    assert code1 == code2 == 0
    one = json.loads(Path(first["outputs"]["manifest"]).read_text())
    two = json.loads(Path(second["outputs"]["manifest"]).read_text())
    return first, second, one, two


def test_full_real_fold_coverage_and_no_test_predictions(user_full_runs):
    _, _, one, _ = user_full_runs
    assert one["counts"] == {"folds": 78, "eligible": 72, "ineligible": 0, "success": 72,
                              "failed": 0, "fallback": 0, "locked": 6, "predictions": 2688}
    assert one["outcome_reads"] == 0 and one["final_test"] == "LOCKED"
    approved = json.loads((ROOT/sp.OUTPUTS[0]).read_text())
    assert [r["fold_id"] for r in one["rows"]] == [r["fold_id"] for r in approved["rows"]]
    for row in one["rows"]:
        if row["stage"] == "test":
            assert row["forecast"] is None and row["params"] is None and row["runtime_seconds"] is None
        else:
            assert row["ml_success"] and row["training"]["training_rows"] == row["origin"]+1-28
            assert row["training"]["preprocessor"]["fit_cutoff"] == str(sp.index_day(row["origin"]).date())
            assert row["runtime_seconds"] > 0
            for h, point in enumerate(row["forecast"]["rows"], 1):
                assert point["fold_id"] == row["fold_id"] and point["protocol"] == f"H{row['horizon']}"
                assert pd.Timestamp(point["date"]) == sp.index_day(row["origin"]+h)
                assert np.isfinite(point["prediction"]) and point["prediction"] >= 0


def test_full_real_replay_integrity_and_pending_acceptance(user_full_runs):
    first, second, one, two = user_full_runs
    assert ml.semantic_view(one) == ml.semantic_view(two)
    assert one["semantic_sha256"] == two["semantic_sha256"]
    assert one["semantic_sha256"] == bs.fingerprint(ml.semantic_view({k: v for k, v in one.items() if k != "semantic_sha256"}))
    assert first["integrity"] == second["integrity"] == "MATCH"
    assert len(one["protected_before_sha256"]) == 66
    assert one["protected_before_sha256"] == one["protected_after_sha256"]
    assert one["E-208"] == "NOT_VERIFIED_PENDING_REVIEW"
    assert Path(ml.__file__).resolve().is_relative_to(ROOT)
