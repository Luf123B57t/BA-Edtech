"""TASK-203 only: real category inputs, toy negatives, no held-out outcome reads."""
from pathlib import Path
import json

import numpy as np
import pandas as pd
from pandas.testing import assert_frame_equal
import pytest

from scripts.reproduce_backtest import stage_backtest
from src.models import baselines as bs
from src.evaluation import splits as sp
from src.features import build as fe

ROOT = Path(__file__).resolve().parents[1]


def toy(n=14):
    return pd.DataFrame({"scenario_id": "SIM_42_MAIN", "published_domain": "STEM",
                         "date": pd.date_range(sp.ANCHOR, periods=n),
                         fe.TARGET: np.arange(1, n + 1, dtype=np.int64)})


def selected(horizon=28, category="STEM", stage="tuning", origin=365):
    return sp.Fold(horizon, stage, origin, category)


@pytest.fixture(scope="session")
def data():
    return sp.load_design_data(ROOT)


@pytest.mark.parametrize("horizon", [1, 7, 8, 28, 56])
@pytest.mark.parametrize("model", bs.MODELS)
def test_hand_calculated_multistep(horizon, model):
    history = toy()
    result = bs.forecast_history(history, origin=history.date.iloc[-1], horizon=horizon, model=model)
    # Last observed week = 8,9,10,11,12,13,14. h8 repeats8, not a future actual.
    expected = [14] * horizon if model == "naive" else ([8, 9, 10, 11, 12, 13, 14] * 8)[:horizon]
    assert result.prediction.tolist() == expected
    assert result.horizon_day.tolist() == list(range(1, horizon + 1))
    assert result.date.iloc[0] == pd.Timestamp("2024-01-15")
    assert result.date.iloc[-1] == pd.Timestamp("2024-01-14") + pd.Timedelta(days=horizon)


def test_weekly_periodicity_and_full_output_contract():
    result = bs.forecast_history(toy(), origin=pd.Timestamp("2024-01-14"),
                                 horizon=56, model="seasonal_naive_7")
    assert (result.prediction.to_numpy().reshape(8, 7) == np.arange(8, 15)).all()
    assert {c: str(t) for c, t in result.dtypes.items()} == bs.SCHEMA
    assert result.prediction.ge(0).all() and not result.duplicated([*fe.SERIES, "model", "date"]).any()
    assert result.as_of_utc.eq(pd.Timestamp("2024-01-14T23:59:59.999999999Z")).all()
    assert result.attrs == {"version": bs.VERSION, "provenance": "DERIVED_FROM_SYNTHETIC_HISTORY",
                            "history_rows": 14, "history_max_actual_date": "2024-01-14T00:00:00",
                            "future_actuals_used": False, "calendar_event_features_used": False}
    assert fe.TARGET not in result and "expected_rate" not in result


@pytest.mark.parametrize("n,model,works", [(1, "naive", True), (1, "seasonal_naive_7", False),
                                         (6, "seasonal_naive_7", False), (7, "seasonal_naive_7", True)])
def test_start_of_series_minimum_history(n, model, works):
    history = toy(n)
    if works:
        result = bs.forecast_history(history, origin=history.date.iloc[-1], horizon=56, model=model)
        assert result.prediction.iloc[0] == (n if model == "naive" else 1)
    else:
        with pytest.raises(bs.BaselineError, match="Insufficient history"):
            bs.forecast_history(history, origin=history.date.iloc[-1], horizon=56, model=model)


@pytest.mark.parametrize("category", ["STEM", "Social Sciences"])
@pytest.mark.parametrize("horizon", [28, 56])
@pytest.mark.parametrize("model", bs.MODELS)
@pytest.mark.parametrize("poison", [99999999, np.nan, "FORBIDDEN_FUTURE_ACTUAL"])
def test_future_and_other_category_poison_invariance(data, category, horizon, model, poison):
    fold = selected(horizon, category)
    expected = bs.forecast_fold(data, fold, model)
    changed = data.copy()
    changed[fe.TARGET] = changed[fe.TARGET].astype(object)
    changed.loc[changed.time_index.gt(fold.origin) | changed.published_domain.ne(category), fe.TARGET] = poison
    actual = bs.forecast_fold(changed, fold, model)
    assert_frame_equal(actual, expected)
    assert actual.attrs == expected.attrs
    assert bs.fingerprint(bs.serialize_forecast(actual)) == bs.fingerprint(bs.serialize_forecast(expected))


@pytest.mark.parametrize("model", bs.MODELS)
def test_each_category_uses_own_origin_and_week(data, model):
    for category in fe.MEMBERS:
        fold = selected(category=category)
        prefix = data.loc[data.published_domain.eq(category) & data.time_index.le(365)].sort_values("date")
        result = bs.forecast_fold(data, fold, model)
        values = prefix[fe.TARGET].astype(int).tolist()
        expected = [values[-1]] * 28 if model == "naive" else values[-7:] * 4
        assert result.prediction.tolist() == expected
        assert result.published_domain.eq(category).all()


@pytest.mark.parametrize("defect", ["null", "negative", "fractional", "infinity", "text", "bool",
                                    "gap", "duplicate", "origin_missing", "mixed_category",
                                    "mixed_scenario", "null_key", "date_dtype", "nonmidnight"])
@pytest.mark.parametrize("model", bs.MODELS)
def test_invalid_histories_fail_without_imputation(defect, model):
    history = toy()
    origin = history.date.iloc[-1]
    if defect in ("null", "negative", "fractional", "infinity", "text", "bool"):
        history[fe.TARGET] = history[fe.TARGET].astype(object)
        history.loc[3, fe.TARGET] = {"null": None, "negative": -1, "fractional": 1.5,
                                    "infinity": np.inf, "text": "INVALID", "bool": True}[defect]
    elif defect == "gap":
        history = history.drop(3)
    elif defect == "duplicate":
        history = pd.concat([history, history.iloc[[3]]], ignore_index=True)
    elif defect == "origin_missing":
        history = history.iloc[:-1]
    elif defect == "mixed_category":
        history.loc[0, "published_domain"] = "Social Sciences"
    elif defect == "mixed_scenario":
        history.loc[0, "scenario_id"] = "SIM_43_VARIANT"
    elif defect == "null_key":
        history.loc[0, "published_domain"] = None
    elif defect == "date_dtype":
        history["date"] = history.date.astype(str)
    elif defect == "nonmidnight":
        history.loc[0, "date"] += pd.Timedelta(hours=1)
    with pytest.raises(bs.BaselineError):
        bs.forecast_history(history, origin=origin, horizon=28, model=model)


@pytest.mark.parametrize("horizon", [0, -1, 57, 28.0, True])
def test_invalid_horizons(horizon):
    with pytest.raises(bs.BaselineError, match="Horizon"):
        bs.forecast_history(toy(), origin=pd.Timestamp("2024-01-14"), horizon=horizon, model="naive")


@pytest.mark.parametrize("defect", ["empty", "unknown_model", "invalid_origin", "origin_timezone"])
def test_invalid_api_contract(defect):
    history = toy()
    model, origin = "naive", pd.Timestamp("2024-01-14")
    if defect == "empty":
        history = history.iloc[:0]
    elif defect == "unknown_model":
        model = "future_naive"
    elif defect == "invalid_origin":
        origin = "2024-01-14"
    else:
        origin = pd.Timestamp("2024-01-14", tz="UTC")
    with pytest.raises(bs.BaselineError):
        bs.forecast_history(history, origin=origin, horizon=28, model=model)


@pytest.mark.parametrize("defect", ["gap", "duplicate", "cross_scenario", "index_conflict", "truncated_start"])
def test_invalid_real_fold_prefix(data, defect):
    changed = data.copy()
    if defect == "gap":
        changed = changed.loc[~(changed.published_domain.eq("STEM") & changed.time_index.eq(3))]
    elif defect == "duplicate":
        changed = pd.concat([changed, changed.loc[changed.published_domain.eq("STEM")].iloc[[0]]])
    elif defect == "cross_scenario":
        changed.loc[0, "scenario_id"] = "SIM_43_VARIANT"
    elif defect == "index_conflict":
        changed.loc[0, "time_index"] = 2
    else:
        changed = changed.loc[changed.time_index.gt(0)]
    with pytest.raises(bs.BaselineError):
        bs.forecast_fold(changed, selected(), "naive")


@pytest.mark.parametrize("fold", [selected(stage="test", origin=955), selected(56, stage="test", origin=955),
                                  selected(stage="test", origin=983)])
def test_final_test_blocked_before_data_access(fold):
    with pytest.raises(bs.BaselineError, match="FINAL_TEST_LOCKED"):
        bs.forecast_fold(object(), fold, "naive")


@pytest.mark.parametrize("fold", [selected(stage="validation"), selected(origin=366),
                                  sp.Fold(28, "tuning", 365, "SIM_CAT"),
                                  sp.Fold(28, "tuning", 365, "STEM", "SIM_43_VARIANT")])
def test_invalid_frozen_fold_or_stage(data, fold):
    with pytest.raises(sp.SplitError):
        bs.forecast_fold(data, fold, "naive")


def test_unknown_schedule_unused_and_no_diagnostic_features(data):
    changed = data.copy()
    changed["event_known_at"] = "UNKNOWN_SCHEDULE"
    for field in (*fe.FLAGS, "expected_rate", "noise_component", "trend_factor"):
        changed[field] = "FORBIDDEN_FEATURE"
    assert_frame_equal(bs.forecast_fold(changed, selected(), "seasonal_naive_7"),
                       bs.forecast_fold(data, selected(), "seasonal_naive_7"))


def test_actual_fold_eligibility_schema_and_no_outcome_access(data, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Outcome/scoring/test-unlock access forbidden in TASK-203")
    monkeypatch.setattr(sp, "outcome_labels", forbidden)
    monkeypatch.setattr(sp.AccessLedger, "unlock_final_test", forbidden)
    result = bs.evaluate_design(data)
    assert len(result["rows"]) == 156 and len(result["forecasts"]) == 24
    assert sum(r["prefix_eligible"] is True for r in result["rows"]) == 144
    assert sum(r["prefix_eligible"] is False for r in result["rows"]) == 0
    assert sum(r["prefix_eligible"] is None for r in result["rows"]) == 12
    approved = json.loads((ROOT / sp.OUTPUTS[0]).read_text())
    assert {(r["fold_id"], r["target_start"], r["target_end"]) for r in result["rows"]} == {
        (r["fold_id"], r["target_start"], r["target_end"]) for r in approved["rows"]}
    assert sum(len(f["rows"]) for f in result["forecasts"]) == 1008
    assert all(r["status"] == "NOT_SCORED_LOCKED_OR_DEFERRED" for r in result["rows"] if r["stage"] != "tuning")
    assert all(f["schema"] == bs.SCHEMA for f in result["forecasts"])
    assert result["outcome_reads"] == 0 and result["final_test"] == "LOCKED"
    # Naive values vary over origins/categories: predictions actually came from data.
    assert len({f["rows"][0]["prediction"] for f in result["forecasts"] if f["model"] == "naive"}) > 1


def test_missing_history_only_excludes_affected_scope(data):
    changed = data.copy()
    changed.loc[changed.published_domain.eq("STEM") & changed.time_index.eq(100), fe.TARGET] = np.nan
    result = bs.evaluate_design(changed)
    stem = [r for r in result["rows"] if r["category"] == "STEM" and r["stage"] != "test"]
    social = [r for r in result["rows"] if r["category"] == "Social Sciences" and r["stage"] != "test"]
    assert len(stem) == 72 and all(r["prefix_eligible"] is False for r in stem)
    assert len(social) == 72 and all(r["prefix_eligible"] is True for r in social)
    assert len(result["forecasts"]) == 12


def test_pipeline_replay_transport_and_report_bytes_integrity(tmp_path, monkeypatch):
    guard = [fe.OUTPUT, fe.MANIFEST, sp.OUTPUTS[0], "src/evaluation/splits.py", "config/simulation.yaml"]
    before = {p: fe.sha256(ROOT / p) for p in guard}
    reads = []
    real_read = sp.pq.read_table
    def read_spy(*args, **kwargs):
        reads.append(kwargs)
        return real_read(*args, **kwargs)
    monkeypatch.setattr(sp.pq, "read_table", read_spy)
    staged = stage_backtest(ROOT, tmp_path / "inputs")
    one = bs.run_pipeline(staged, tmp_path / "one")
    two = bs.run_pipeline(staged, tmp_path / "two")
    assert one == two  # All prediction values, schema, provenance and transport hashes.
    assert (tmp_path / "one" / bs.OUTPUT).read_bytes() == (tmp_path / "two" / bs.OUTPUT).read_bytes()
    assert bs.fingerprint(one) == bs.fingerprint(two)
    assert before == {p: fe.sha256(ROOT / p) for p in guard}
    assert len(reads) == 4
    for read in reads:
        if fe.TARGET in read["columns"]:
            assert read["filters"] == [("time_index", "<=", 927)]
    assert Path(bs.__file__).resolve().is_relative_to(ROOT)
    with pytest.raises(bs.BaselineError, match="overwrite"):
        bs.run_pipeline(staged, tmp_path / "one")


def test_source_pin_tampering_rejected_before_loading(tmp_path, monkeypatch):
    real = fe.sha256
    def tampered(path):
        return "0" * 64 if path.name == "simulation.yaml" else real(path)
    monkeypatch.setattr(fe, "sha256", tampered)
    staged = stage_backtest(ROOT, tmp_path / "inputs")
    with pytest.raises(bs.BaselineError, match="source SHA mismatch"):
        bs.run_pipeline(staged, tmp_path)
