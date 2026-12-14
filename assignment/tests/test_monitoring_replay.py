from dataclasses import replace
import json
from datetime import date, datetime, timedelta, timezone

import pytest
import yaml

from scripts import run_monitoring_replay as runner
from scripts.run_monitoring_replay import ASSIGNMENT, build_report
from src.monitoring.replay import Arrival, Forecast, error_metrics, index_stream, mature_pairs, psi, replay

ORIGIN = date(2026, 1, 1)
KEY = ("fixture", "STEM", "H28")


def stamp(day):
    return datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(days=day)


def forecast(day, value=0):
    return Forecast("fixture", "STEM", "H28", ORIGIN, ORIGIN + timedelta(days=day),
                    day, "model-v1", "data-v1", "forecast-v1", stamp(0), value)


def actual(day, value, delay=1, version=1):
    return Arrival("fixture", "STEM", ORIGIN + timedelta(days=day), version, stamp(day + delay), value)


@pytest.fixture
def policy():
    return yaml.safe_load((ASSIGNMENT / "config/monitoring.yaml").read_text())


def test_watermark_hides_late_arrivals_and_future_revisions():
    selection, versions = index_stream(
        [forecast(1, 15), forecast(2, 15)], [actual(1, 10, 3), actual(1, 12, 4, 2), actual(2, 0)]
    )
    assert [a.actual for _, a in mature_pairs(selection, versions, stamp(3))] == [0]
    assert [a.actual for _, a in mature_pairs(selection, versions, stamp(4))] == [10, 0]
    pairs = list(mature_pairs(selection, versions, stamp(5)))
    assert [a.actual_version for _, a in pairs] == [2, 1]
    assert error_metrics(pairs) == {"n_pairs": 2, "n_positive": 1, "n_zero": 1,
                                   "mape_coverage": 0.5, "mae": 9, "mape_pct": 25}


def test_join_cannot_substitute_another_scenario_or_series():
    unrelated = [replace(actual(1, 4), series_id="Social Sciences"),
                 replace(actual(1, 4), scenario_id="other")]
    selection, versions = index_stream([forecast(1)], unrelated)
    assert list(mature_pairs(selection, versions, stamp(5))) == []


def test_duplicate_selection_and_invalid_horizon_are_rejected():
    with pytest.raises(ValueError, match="Duplicate"):
        index_stream([forecast(1), forecast(1)], [])
    with pytest.raises(ValueError, match="Ambiguous"):
        index_stream([forecast(1), replace(forecast(1), prediction_version="revision")], [])
    with pytest.raises(ValueError, match="Invalid forecast"):
        index_stream([replace(forecast(1), horizon_day=2)], [])
    with pytest.raises(ValueError, match="Invalid forecast"):
        index_stream([replace(forecast(1), saved_at=stamp(2))], [])
    with pytest.raises(ValueError, match="Invalid actual revision"):
        index_stream([], [actual(1, 10), actual(1, 11, 2)])


@pytest.mark.parametrize("predicted, expected", [(2, []), (3, ["mae"])])
def test_absolute_threshold_strict_boundary_and_unchanged_windows(policy, predicted, expected):
    data = [forecast(i, predicted) for i in range(1, 22)]
    events = [actual(i, 0) for i in range(1, 22)]
    result = replay(data, events, {KEY: {"mae": 0, "mape_pct": 0}}, {KEY: [0] * 112},
                    policy, [stamp(i) for i in range(20, 25)])
    assert [a["metric"] for a in result["alerts"]] == expected
    assert all(w["mape_pct"] is None for w in result["windows"])
    if expected:
        assert result["alerts"][0]["window_ends"] == [ORIGIN + timedelta(days=20),
                                                   ORIGIN + timedelta(days=21)]


def test_psi_positive_control_and_minimum_samples(policy):
    edges = policy["drift_bin_edges"]
    assert psi([0] * 112, [0] * 99, edges, 100) is None
    assert psi([0] * 112, [0] * 112, edges, 100) == 0
    assert psi([0] * 112, [180] * 112, edges, 100) > 0.2
    result = replay([forecast(i, 180) for i in range(1, 102)], [actual(i, 180) for i in range(1, 102)],
                    {KEY: {"mae": 5, "mape_pct": 20}}, {KEY: [0] * 112},
                    policy, [stamp(i) for i in range(100, 104)])
    assert [alert["metric"] for alert in result["alerts"]] == ["psi"]
    assert result["alerts"][0]["model_versions"] == ["model-v1"]


def test_packaged_replay_uses_fixed_versions_and_full_target_support(policy):
    result = build_report(policy)
    assert len(result["pairs"]) == 112
    assert len({(x["forecast"]["series_id"], x["forecast"]["target_date"]) for x in result["pairs"]}) == 112
    assert {x["forecast"]["horizon_day"] for x in result["pairs"]} == set(range(1, 29))
    assert all(x["forecast"]["saved_at"] < x["actual"]["arrived_at"] for x in result["pairs"])
    assert sum((x["actual"]["arrived_at"].date() - x["actual"]["target_date"]).days == 4
               for x in result["pairs"]) == 12
    assert max(row["psi_current_n"] for row in result["windows"]) == 56
    assert all(row["psi"] is None for row in result["windows"])
    assert result["reference_split"] == "diagnostic"
    assert result["inputs"][result["reference_source"]]
    assert [(a["series_id"], a["metric"], a["watermark"].date().isoformat())
            for a in result["alerts"]] == [
        ("STEM", "mae", "2026-09-05"),
        ("Social Sciences", "mae", "2026-09-05"),
        ("Social Sciences", "mape", "2026-09-30"),
    ]
    assert [a["threshold"] for a in result["alerts"]] == pytest.approx([14.263504884, 7.887539863, 74.659984603])
    assert [a["value"] for a in result["alerts"]] == pytest.approx([47.628228309, 12.874207789, 100.878904151])
    assert [result["reference"][domain]["n_positive"] for domain in policy["domains"]] == [83, 82]


def test_tuning_origins_with_equal_sample_size_are_rejected(policy):
    policy["validation_origins"] = [365, 393, 421]
    with pytest.raises(ValueError, match="frozen diagnostic split"):
        build_report(policy)


@pytest.mark.parametrize("defect", ["duplicate", "missing", "changed_point", "changed_model"])
def test_diagnostic_evidence_requires_exact_keys_and_model(policy, defect):
    evidence = json.loads(runner.VALIDATION_EVIDENCE.read_text())
    forecasts = runner.load_forecasts(policy, policy["validation_origins"])
    records = runner.pq.read_table(
        runner.SERIES, columns=["published_domain", "time_index", "category_enrollments"],
        filters=[("time_index", ">", 871), ("time_index", "<=", 955)],
    ).to_pylist()
    rows = evidence["diagnostic_intervals"]
    index = next(i for i, row in enumerate(rows) if row["scope"] == "H28:STEM:daily:1")
    if defect == "duplicate":
        rows.append(rows[index].copy())
    elif defect == "missing":
        rows.pop(index)
    elif defect == "changed_point":
        rows[index]["point"] += 1
    else:
        evidence["selection"]["model"] = "naive"
    with pytest.raises(ValueError, match="validation key|Validation row|declared keys or model"):
        runner.validation_reference(policy, "SIM_42_MAIN", evidence, forecasts, records)
