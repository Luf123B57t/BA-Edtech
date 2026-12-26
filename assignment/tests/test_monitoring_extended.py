"""Targeted audit of the saved extension; no model fitting or evaluation rerun."""
from copy import deepcopy
from datetime import date, datetime, timedelta
import json
from math import log

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from scripts import run_monitoring_extended as ext
from scripts import run_monitoring_replay as old
from src.features import build as fe
from src.models import ml
from src.monitoring.replay import psi


@pytest.fixture(scope="module")
def report():
    return json.loads((ext.DIRECTORY / "monitoring_report.json").read_text())


def independent_psi(reference, current, edges, minimum=100):
    if len(reference) < minimum or len(current) < minimum:
        return None
    def proportions(values):
        counts = np.histogram(values, bins=[-np.inf, *edges, np.inf])[0]
        return (counts + .5) / (len(values) + .5 * len(counts))
    a, b = proportions(reference), proportions(current)
    return sum((y - x) * log(y / x) for x, y in zip(a, b))


def test_archived_windows_predictions_versions_and_errors_unchanged(report):
    archived = old.load_forecasts(ext.base_policy(), (955, 983))
    selected = {(p["forecast"]["series_id"], p["forecast"]["target_date"]): p for p in report["pairs"]}
    for f in archived:
        p = selected[f.series_id, str(f.target_date)]
        for name in ("predicted", "prediction_version", "model_version", "data_version", "horizon_day"):
            assert p["forecast"][name] == getattr(f, name)
        assert p["forecast"]["saved_at"] == str(f.saved_at)
    previous = json.loads((ext.ASSIGNMENT / "reports/monitoring-replay.json").read_text())
    for a in previous["alerts"]:
        match = next(b for b in report["alerts"] if (b["series_id"], b["metric"], b["watermark"]) ==
                     (a["series_id"], a["metric"], a["watermark"]))
        assert all(match[k] == v for k, v in a.items())
    assert report["reference"] == previous["reference"]
    changed = {k for k in previous["policy"] if previous["policy"][k] != report["policy"][k]}
    assert changed == {"origins", "last_monitor_index"}


def test_four_contiguous_h28_windows_and_exact_observation_join(report):
    records = pq.read_table(old.SERIES).to_pandas()
    assert len(report["pairs"]) == 224
    keys = {(p["forecast"]["series_id"], p["forecast"]["target_date"]) for p in report["pairs"]}
    assert len(keys) == 224
    for domain in report["policy"]["domains"]:
        pairs = [p for p in report["pairs"] if p["forecast"]["series_id"] == domain]
        assert sorted(p["forecast"]["target_date"] for p in pairs) == pd.date_range("2026-08-14", "2026-12-03").strftime("%Y-%m-%d").tolist()
        for origin in ext.ORIGINS:
            block = [p for p in pairs if pd.Timestamp(p["forecast"]["as_of"]) == ext.ANCHOR + pd.Timedelta(days=origin)]
            assert len(block) == 28
            assert {p["forecast"]["horizon_day"] for p in block} == set(range(1, 29))
        for p in pairs:
            f, a = p["forecast"], p["actual"]
            target = pd.Timestamp(f["target_date"])
            assert (target - pd.Timestamp(f["as_of"])).days == f["horizon_day"]
            assert f["target_date"] == a["target_date"] and f["scenario_id"] == a["scenario_id"]
            assert f["series_id"] == a["series_id"]
            row = records.loc[records.published_domain.eq(domain) & records.date.eq(target)].iloc[0]
            assert a["actual"] == row.category_enrollments
            offset = (target - pd.Timestamp("2026-08-14")).days + 1
            delay = 4 if offset % 9 == 0 else 1
            assert pd.Timestamp(a["arrived_at"]) == target.tz_localize("UTC") + pd.Timedelta(days=delay, hours=9)
            assert pd.Timestamp(f["saved_at"]) < pd.Timestamp(a["arrived_at"])
    assert report["coverage"]["replay_final_watermark"] == "2026-12-04 23:59:00+00:00"


@pytest.mark.parametrize("origin", ext.NEW_ORIGINS)
@pytest.mark.parametrize("domain", ("STEM", "Social Sciences"))
def test_chronological_training_receipts_and_poisoned_future(origin, domain):
    saved = json.loads((ext.DIRECTORY / "additional_forecasts.json").read_text())
    receipt = next(r for r in saved["runs"] if r["origin"] == origin and r["series_id"] == domain)
    assert ext.check_recipe() == saved["recipe_sha256"]
    assert saved["recipe"] == ml.recipe()
    data = ext.forecast_input(origin, domain)
    cutoff = ext.ANCHOR + pd.Timedelta(days=origin)
    assert data.loc[data.date.gt(cutoff), fe.TARGET].isna().all()
    _, X, y, state = ml.prepare_history(data, origin=cutoff, horizon=28)
    assert state == receipt["training"]
    assert pd.Timestamp(state["training_date_max"]) <= cutoff
    assert pd.Timestamp(state["training_feature_as_of_max"]) < cutoff
    assert receipt["params"] == saved["recipe"]["params"] | {k:v for k,v in receipt["params"].items() if k not in saved["recipe"]["params"]}
    assert receipt["forecast"]["metadata"]["future_actuals_used"] is False
    poisoned = data.copy()
    poisoned.loc[poisoned.date.gt(cutoff), fe.TARGET] = 9e99
    _, poison_X, poison_y, poison_state = ml.prepare_history(poisoned, origin=cutoff, horizon=28)
    pd.testing.assert_frame_equal(X, poison_X)
    np.testing.assert_array_equal(y, poison_y)
    assert state == poison_state
    predictor = lambda batch: batch["lag_1"].to_numpy() + 1
    a = fe.recursive_feature_path(data, cutoff, 28, predictor)
    b = fe.recursive_feature_path(poisoned, cutoff, 28, predictor)
    pd.testing.assert_frame_equal(a, b)


def test_every_watermark_counts_psi_and_rolling_errors_independently(report):
    source = pq.read_table(old.SERIES).to_pandas()
    for row in report["windows"]:
        domain, watermark = row["series_id"], pd.Timestamp(row["watermark"])
        arrived = [p for p in report["pairs"] if p["forecast"]["series_id"] == domain
                   and pd.Timestamp(p["actual"]["arrived_at"]) <= watermark]
        baseline = source.loc[source.published_domain.eq(domain) & source.time_index.between(844, 955), fe.TARGET].tolist()
        assert row["psi_reference_n"] == len(baseline) == 112
        if arrived:
            end = max(pd.Timestamp(p["actual"]["target_date"]) for p in arrived)
            recent = [p["actual"]["actual"] for p in arrived if pd.Timestamp(p["actual"]["target_date"]) > end - pd.Timedelta(days=112)]
            window = [p for p in arrived if pd.Timestamp(p["actual"]["target_date"]) > end - pd.Timedelta(days=28)]
        else:
            recent, window = [], []
        assert row["psi_current_n"] == len(recent)
        calculated = independent_psi(baseline, recent, report["policy"]["drift_bin_edges"])
        assert (row["psi"] is None) == (calculated is None)
        if calculated is not None:
            assert row["psi"] == pytest.approx(calculated, abs=1e-14)
        assert row["n_pairs"] == len(window)
        assert row["n_positive"] == sum(p["actual"]["actual"] > 0 for p in window)
        if window:
            errors = [abs(p["forecast"]["predicted"] - p["actual"]["actual"]) for p in window]
            rel = [e / p["actual"]["actual"] for e,p in zip(errors,window) if p["actual"]["actual"] > 0]
            assert row["mae"] == pytest.approx(np.mean(errors))
            assert row["mape_pct"] == pytest.approx(np.mean(rel) * 100) if rel else row["mape_pct"] is None
        else:
            assert row["mae"] is None and row["mape_pct"] is None


@pytest.mark.parametrize("n", (0, 99, 100, 112))
def test_psi_minimum_and_bins_independent(n):
    edges = [1,20,40,80,160]
    reference = ([0,1,19,20,39,40,79,80,159,160,200] * 11)[:112]
    current = ([0,1,20,40,80,160,240] * 16)[:n]
    expected = independent_psi(reference, current, edges)
    assert psi(reference, current, edges, 100) == (pytest.approx(expected) if expected is not None else None)
    assert psi(reference[:99], current, edges, 100) is None
    assert psi([0]*112, [0]*112, edges, 100) == 0


def test_first_eligible_psi_final_distribution_and_numerical_results(report):
    expected = {"STEM": (0.20577811711922953,15.052536176346946,76.11975388314927),
                "Social Sciences": (0.46295412937531377,9.601064391895484,71.14743041724924)}
    for domain, values in expected.items():
        rows = [r for r in report["windows"] if r["series_id"] == domain]
        first = next(r for r in rows if r["psi"] is not None)
        assert first["watermark"] == "2026-11-23 23:59:00+00:00" and first["psi_current_n"] == 100
        assert all(r["psi"] is None for r in rows if r["psi_current_n"] < 100)
        assert (rows[-1]["psi"],rows[-1]["mae"],rows[-1]["mape_pct"]) == pytest.approx(values)
        assert rows[-1]["psi_current_n"] == 112
        distribution = [r for r in report["distribution"] if r["series_id"] == domain]
        assert sum(r["reference_count"] for r in distribution) == 112
        assert sum(r["current_count"] for r in distribution) == 112
        assert sum(r["psi_contribution"] for r in distribution) == pytest.approx(values[0])
        assert sum(r["reference_proportion"] for r in distribution) == pytest.approx(1)
        assert sum(r["current_proportion"] for r in distribution) == pytest.approx(1)


def test_alerts_thresholds_streaks_separation_and_actions(report):
    assert len(report["alerts"]) == 10
    assert sum(a["metric"] == "psi" for a in report["alerts"]) == 2
    assert sum(a["metric"] == "mae" for a in report["alerts"]) == 6
    assert sum(a["metric"] == "mape" for a in report["alerts"]) == 2
    for a in report["alerts"]:
        assert a["value"] > a["threshold"]
        assert a["automatic_retraining"] is False
        row = next(r for r in report["windows"] if r["series_id"] == a["series_id"] and r["watermark"] == a["watermark"])
        assert row["breaches"][a["metric"]]["eligible"]
        if a["metric"] == "psi":
            assert a["alert_type"] == "DATA_DRIFT" and a["action"] == "REVIEW_DATA_DRIFT_NO_AUTOMATIC_RETRAIN"
            assert len(a["window_ends"]) == 1 and row["psi_current_n"] >= 100
        else:
            assert a["alert_type"] == "FORECAST_PERFORMANCE"
            assert a["action"] == "REVIEW_AND_CONSIDER_RETRAIN"
            assert len(set(a["window_ends"])) == 2
            candidates = [r for r in report["windows"] if r["series_id"] == a["series_id"] and r["watermark"] <= a["watermark"]]
            for end in a["window_ends"]:
                assert any(r["window_end"] == end and r["breaches"][a["metric"]]["breach"] for r in candidates)
            assert a["threshold"] == pytest.approx(report["reference"][a["series_id"]]["mae" if a["metric"] == "mae" else "mape_pct"] * 1.25)


def test_saved_replay_exactly_matches_recomputation_without_fitting(report, monkeypatch):
    monkeypatch.setattr(ml, "fit_history", lambda *a,**k: pytest.fail("Unexpected model fit"))
    rebuilt = json.loads(json.dumps(ext.build_report(), default=str))
    assert rebuilt == report


def test_duplicate_forecast_generation_refuses_overwrite():
    with pytest.raises(ValueError, match="Refusing to overwrite"):
        ext.generate_forecasts(ext.DIRECTORY / "additional_forecasts.json")


def test_exports_keep_unavailable_psi_and_summary_support(report, tmp_path):
    ext.export_data(report, tmp_path)
    psi_frame = pd.read_csv(tmp_path / "psi_results.csv")
    assert psi_frame.loc[psi_frame.psi_current_n.lt(100), "psi"].isna().all()
    assert psi_frame.loc[psi_frame.psi_current_n.ge(100), "psi"].notna().all()
    pairs = pd.read_csv(tmp_path / "extended_forecast_pairs.csv")
    assert pairs.groupby("forecast_source").size().to_dict() == {"PUBLISHED_SNAPSHOT":112,"MONITORING_ONLY_EXTENSION":112}
    summary = json.loads((tmp_path / "monitoring_summary.json").read_text())
    for domain in report["policy"]["domains"]:
        category = summary["categories"][domain]
        assert category["overall_monitoring_metrics"]["n_pairs"] == 112
        assert len(category["scheduled_windows"]) == 4
        assert all(w["n_pairs"] == 28 for w in category["scheduled_windows"])
