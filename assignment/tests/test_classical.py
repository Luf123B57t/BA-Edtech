"""Focused TASK-204 native ETS tests. Outcomes/final-test prefixes stay locked."""
from pathlib import Path
import json

import numpy as np
import pandas as pd
import pytest

from scripts.reproduce_backtest import stage_backtest
from src.models import classical as cl
from src.models import baselines as bs
from src.evaluation import splits as sp
from src.features import build as fe

ROOT = Path(__file__).resolve().parents[1]


def toy(values):
    return pd.DataFrame({"scenario_id": "SIM_42_MAIN", "published_domain": "STEM",
                         "date": pd.date_range(sp.ANCHOR, periods=len(values)), fe.TARGET: values})


def fold(horizon=28, category="STEM", stage="tuning", origin=365):
    return sp.Fold(horizon, stage, origin, category)


@pytest.fixture(scope="session")
def data():
    return sp.load_design_data(ROOT)


@pytest.mark.parametrize("horizon", [28, 56])
@pytest.mark.parametrize("values", [[0] * 14, [7] * 14, list(range(1, 15)), [1, 9, 2, 8, 3, 7, 4] * 2])
def test_real_ets_known_series_level_recursion(values, horizon):
    history = toy(values)
    result = cl.fit_history(history, origin=history.date.iloc[-1], horizon=horizon)
    expected = float(values[0])
    for value in values:
        expected = 0.2 * value + 0.8 * expected
    assert result["classical_success"] and result["fit_status"] == "CLASSICAL_FIT_SUCCESS"
    assert result["prediction_source"] == "CLASSICAL_ETS" and result["error"] is None
    assert result["params"]["smoothing_level"] == 0.2
    assert result["params"]["initial_level"] == values[0]
    assert result["params"]["final_level"] == pytest.approx(expected, abs=1e-12)
    assert len(result["forecast"]["rows"]) == horizon
    assert all(r["prediction"] == pytest.approx(expected, abs=1e-12) for r in result["forecast"]["rows"])
    assert result["runtime_seconds"] > 0 and np.isfinite(result["runtime_seconds"])
    assert result["forecast"]["schema"] == cl.SCHEMA
    assert result["forecast"]["metadata"]["units"] == "registrations/category/day"
    assert result["clipped_prediction_count"] == 0
    if values == list(range(1, 15)):
        assert expected != values[-1]  # Genuine smoothed-state fit, distinct from Naive.


@pytest.mark.parametrize("n,works", [(1, False), (2, True)])
def test_minimum_history_boundary(n, works):
    history = toy(list(range(n)))
    if works:
        result = cl.fit_history(history, origin=history.date.iloc[-1], horizon=28)
        assert result["classical_success"]
    else:
        with pytest.raises(cl.ClassicalError, match="Insufficient"):
            cl.fit_history(history, origin=history.date.iloc[-1], horizon=28)


@pytest.mark.parametrize("horizon", [28, 56])
@pytest.mark.parametrize("category", ["STEM", "Social Sciences"])
@pytest.mark.parametrize("scope", ["future", "other_category"])
@pytest.mark.parametrize("poison", [999999999, np.nan, "POISONED_TARGET"])
def test_future_target_and_other_category_isolation(data, horizon, category, scope, poison):
    selected = fold(horizon, category)
    expected = cl.fit_fold(data, selected)
    changed = data.copy()
    changed[fe.TARGET] = changed[fe.TARGET].astype(object)
    mask = changed.time_index.gt(365) if scope == "future" else changed.published_domain.ne(category)
    changed.loc[mask, fe.TARGET] = poison
    actual = cl.fit_fold(changed, selected)
    assert cl.semantic_view(actual) == cl.semantic_view(expected)


@pytest.mark.parametrize("horizon", [28, 56])
@pytest.mark.parametrize("category", ["STEM", "Social Sciences"])
def test_row_order_and_repeatability(data, horizon, category):
    selected = fold(horizon, category)
    one = cl.fit_fold(data, selected)
    two = cl.fit_fold(data.sample(frac=1, random_state=84), selected)
    assert cl.semantic_view(one) == cl.semantic_view(two)
    assert bs.fingerprint(cl.semantic_view(one)) == bs.fingerprint(cl.semantic_view(two))


@pytest.mark.parametrize("defect", ["gap", "duplicate", "null", "negative", "fractional", "bool", "text",
                                    "infinity", "date_dtype", "nonmidnight", "empty", "mixed_category", "mixed_scenario"])
def test_invalid_history_fails_before_fit_no_fallback(defect, monkeypatch):
    history = toy(list(range(14)))
    origin = history.date.iloc[-1]
    if defect in ("null", "negative", "fractional", "bool", "text", "infinity"):
        history[fe.TARGET] = history[fe.TARGET].astype(object)
        history.loc[2, fe.TARGET] = {"null": None, "negative": -1, "fractional": 0.5,
                                    "bool": True, "text": "INVALID", "infinity": np.inf}[defect]
    elif defect == "gap":
        history = history.drop(2)
    elif defect == "duplicate":
        history = pd.concat([history, history.iloc[[2]]])
    elif defect == "date_dtype":
        history["date"] = history.date.astype(str)
    elif defect == "nonmidnight":
        history.loc[2, "date"] += pd.Timedelta(hours=1)
    elif defect == "empty":
        history = history.iloc[:0]
    elif defect == "mixed_category":
        history.loc[2, "published_domain"] = "Social Sciences"
    else:
        history.loc[2, "scenario_id"] = "SIM_43_VARIANT"
    def forbidden(*args, **kwargs):
        raise AssertionError("Invalid input must not reach ETS")
    monkeypatch.setattr(cl, "SimpleExpSmoothing", forbidden)
    with pytest.raises(cl.ClassicalError):
        cl.fit_history(history, origin=origin, horizon=28)


@pytest.mark.parametrize("horizon", [0, 57, -1, 28.0, True])
def test_invalid_horizon(horizon):
    with pytest.raises(cl.ClassicalError, match="Horizon"):
        cl.fit_history(toy([1, 2]), origin=sp.index_day(1), horizon=horizon)


@pytest.mark.parametrize("selected", [fold(stage="test", origin=955), fold(stage="test", origin=983),
                                      fold(56, stage="test", origin=955)])
def test_final_test_guard_before_any_data_or_fit(selected, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("No test prefix/model access")
    monkeypatch.setattr(cl, "SimpleExpSmoothing", forbidden)
    with pytest.raises(cl.ClassicalError, match="FINAL_TEST_LOCKED"):
        cl.fit_fold(object(), selected)


@pytest.mark.parametrize("selected", [fold(stage="invalid"), fold(origin=366),
                                      sp.Fold(28, "tuning", 365, "SIM_CAT"),
                                      sp.Fold(28, "tuning", 365, "STEM", "SIM_43_VARIANT")])
def test_invalid_stage_category_scenario(data, selected):
    with pytest.raises(sp.SplitError):
        cl.fit_fold(data, selected)


@pytest.mark.parametrize("failure", ["raise", "nonfinite", "wrong_length"])
def test_fit_failures_are_explicit_and_fallback_not_classical(failure, data, monkeypatch):
    class FailedETS:
        def __init__(self, *args, **kwargs):
            pass
        def fit(self, **kwargs):
            if failure == "raise":
                raise RuntimeError("Injected ETS fit failure")
            return self
        def forecast(self, horizon):
            return np.full(horizon, np.nan) if failure == "nonfinite" else np.ones(horizon - 1)
    monkeypatch.setattr(cl, "SimpleExpSmoothing", FailedETS)
    result = cl.fit_fold(data, fold())
    assert result["fit_status"] == "MODEL_FIT_FAILED" and not result["classical_success"]
    assert result["prediction_source"] == "FALLBACK_BASELINE"
    assert result["fallback_model"] == "seasonal_naive_7"
    assert result["error"]["message"] and result["runtime_seconds"] > 0
    expected = bs.forecast_fold(data, fold(), "seasonal_naive_7").prediction.tolist()
    assert [r["prediction"] for r in result["forecast"]["rows"]] == expected
    assert all(r["model"].startswith("FALLBACK_BASELINE:") for r in result["forecast"]["rows"])


def test_short_valid_history_fit_failure_has_declared_naive_fallback(monkeypatch):
    def failed(*args, **kwargs):
        raise RuntimeError("Injected failure")
    monkeypatch.setattr(cl, "SimpleExpSmoothing", failed)
    result = cl.fit_history(toy([3, 5]), origin=sp.index_day(1), horizon=28)
    assert result["fallback_model"] == "naive" and not result["classical_success"]
    assert all(r["prediction"] == 5 for r in result["forecast"]["rows"])


def test_warning_and_clamp_are_recorded(monkeypatch):
    import warnings
    class NegativeForecastETS:
        def __init__(self, *args, **kwargs):
            pass
        def fit(self, **kwargs):
            warnings.warn("Injected fitting warning", RuntimeWarning)
            self.params = {"smoothing_level": .2, "initial_level": 1.}
            self.level = np.array([1.])
            return self
        def forecast(self, horizon):
            return np.full(horizon, -0.01)
    monkeypatch.setattr(cl, "SimpleExpSmoothing", NegativeForecastETS)
    result = cl.fit_history(toy([1, 2]), origin=sp.index_day(1), horizon=28)
    assert result["clipped_prediction_count"] == 28
    assert all(r["prediction"] == 0 for r in result["forecast"]["rows"])
    assert result["warnings"] == [{"category": "RuntimeWarning", "message": "Injected fitting warning"}]


def test_no_events_or_diagnostic_features_used(data):
    changed = data.copy()
    for key in ["event_known_at", *fe.FLAGS, "expected_rate", "noise_component", "trend_factor"]:
        changed[key] = "FORBIDDEN_FEATURE"
    assert cl.semantic_view(cl.fit_fold(changed, fold())) == cl.semantic_view(cl.fit_fold(data, fold()))


def test_integration_real_fit_each_non_test_fold_no_outcomes(data, monkeypatch):
    real = cl.SimpleExpSmoothing
    seen = []
    def spy(values, **kwargs):
        seen.append((len(values), kwargs.copy()))
        return real(values, **kwargs)
    def forbidden(*args, **kwargs):
        raise AssertionError("No outcomes/unlock in TASK-204")
    monkeypatch.setattr(cl, "SimpleExpSmoothing", spy)
    monkeypatch.setattr(sp, "outcome_labels", forbidden)
    monkeypatch.setattr(sp.AccessLedger, "unlock_final_test", forbidden)
    result = cl.evaluate_design(data)
    assert result["E-207"] == "PASS"
    assert result["counts"] == {"folds": 78, "eligible_non_test": 72, "ineligible_non_test": 0,
                                "locked": 6, "classical_fit_success": 72, "classical_fit_failed": 0,
                                "fallback": 0, "predictions": 2688}
    expected = [f for f in sp.folds() if f.stage != "test"]
    assert len(seen) == 72 and [n for n, _ in seen] == [f.origin + 1 for f in expected]
    assert all(v["initialization_method"] == "known" for _, v in seen)
    for row in result["rows"]:
        if row["stage"] == "test":
            assert row["forecast"] is None and row["params"] is None and row["runtime_seconds"] is None
            continue
        assert row["params"]["smoothing_level"] == .2
        assert row["runtime_seconds"] > 0
        output = row["forecast"]
        assert output["schema"] == cl.SCHEMA
        assert output["metadata"]["history_rows"] == row["origin"] + 1
        assert output["metadata"]["history_max_actual_date"] == sp.index_day(row["origin"]).isoformat()
        assert output["metadata"]["recipe_sha256"] == result["recipe_sha256"]
        for h, point in enumerate(output["rows"], 1):
            assert point["horizon_day"] == h and point["horizon"] == row["horizon"]
            assert pd.Timestamp(point["date"]) == sp.index_day(row["origin"] + h)
            assert point["published_domain"] == row["published_domain"]
            assert point["origin"] == row["origin"] and point["scenario_id"] == row["scenario_id"]
            assert np.isfinite(point["prediction"]) and point["prediction"] >= 0
    assert result["outcome_reads"] == 0 and result["final_test"] == "LOCKED"


def test_ineligible_scope_does_not_impute_or_mask_acceptance(data):
    changed = data.copy()
    changed.loc[changed.published_domain.eq("STEM") & changed.time_index.eq(100), fe.TARGET] = np.nan
    result = cl.evaluate_design(changed)
    assert result["E-207"] == "FAIL"
    assert result["counts"]["classical_fit_success"] == 36
    assert result["counts"]["ineligible_non_test"] == 36 and result["counts"]["fallback"] == 0


def test_failed_fits_never_satisfy_e207(data, monkeypatch):
    def failed(*args, **kwargs):
        raise RuntimeError("Injected failure on all folds")
    monkeypatch.setattr(cl, "SimpleExpSmoothing", failed)
    result = cl.evaluate_design(data)
    assert result["E-207"] == "FAIL"
    assert result["counts"]["classical_fit_success"] == 0
    assert result["counts"]["classical_fit_failed"] == result["counts"]["fallback"] == 72
    assert all(r["error"]["message"] == "Injected failure on all folds" for r in result["rows"] if r["eligible"])


def test_two_temp_replays_reload_schema_provenance_integrity(tmp_path, monkeypatch):
    reads = []
    real = sp.pq.read_table
    def spy(*args, **kwargs):
        reads.append(kwargs)
        return real(*args, **kwargs)
    monkeypatch.setattr(sp.pq, "read_table", spy)
    guard = [fe.OUTPUT, fe.MANIFEST, sp.OUTPUTS[0], "src/models/baselines.py", "config/simulation.yaml"]
    before = {p: fe.sha256(ROOT / p) for p in guard}
    staged = stage_backtest(ROOT, tmp_path / "inputs")
    one = cl.run_pipeline(staged, tmp_path / "one")
    two = cl.run_pipeline(staged, tmp_path / "two")
    assert cl.semantic_view(one) == cl.semantic_view(two)
    assert one["semantic_sha256"] == two["semantic_sha256"]
    assert one["semantic_sha256"] == bs.fingerprint(cl.semantic_view({k: v for k, v in one.items() if k != "semantic_sha256"}))
    for directory, expected in [("one", one), ("two", two)]:
        loaded = json.loads((tmp_path / directory / cl.OUTPUTS[0]).read_text())
        assert loaded == expected and loaded["E-207"] == "PASS"
        assert (tmp_path / directory / cl.OUTPUTS[1]).read_text() == cl.render_report(expected)
    assert before == {p: fe.sha256(ROOT / p) for p in guard}
    assert len(reads) == 4
    assert all(r["filters"] == [("time_index", "<=", 927)] for r in reads if fe.TARGET in r["columns"])
    assert Path(cl.__file__).resolve().is_relative_to(ROOT)
    with pytest.raises(cl.ClassicalError, match="overwrite"):
        cl.run_pipeline(staged, tmp_path / "one")


def test_source_hash_tamper_rejected(tmp_path, monkeypatch):
    real = fe.sha256
    def tampered(path):
        return "0" * 64 if path.name == "simulation.yaml" else real(path)
    monkeypatch.setattr(fe, "sha256", tampered)
    staged = stage_backtest(ROOT, tmp_path / "inputs")
    with pytest.raises(cl.ClassicalError, match="source SHA mismatch"):
        cl.run_pipeline(staged, tmp_path)
