"""Frontend regressions against saved responses; no scientific execution or network."""
import csv
from contextlib import nullcontext
from copy import deepcopy
import io
import json
from pathlib import Path
import shutil
from zipfile import ZipFile

from fastapi.testclient import TestClient
import httpx
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from app import dashboard as core
from deploy.task303 import api, dashboard as legacy, release
from frontend import artifacts, charts, dashboard as ui, pages

ROOT = Path(__file__).resolve().parents[1]
PIN = "04ea0d1645624f2d8eb29dfbc39ca413cf235eab7babc2e40715f78c7fa1c133"


@pytest.fixture(autouse=True)
def config(monkeypatch):
    monkeypatch.setenv("TASK303_RELEASE_SHA256", PIN)
    monkeypatch.setenv("TASK303_LOCAL", "1")
    monkeypatch.setenv("TASK303_API_URL", "http://127.0.0.1:8001")


@pytest.fixture(scope="module")
def client():
    with TestClient(api.create_app(ROOT, PIN)) as http:
        yield http


def render_script():
    import streamlit as st
    from frontend.dashboard import ROOT, main
    main(client=st.session_state["_client"], root=st.session_state.get("_root", ROOT))


def render(client, root=ROOT, **query):
    app = AppTest.from_function(render_script, default_timeout=30)
    app.session_state["_client"] = client
    app.session_state["_root"] = root
    app.query_params.update(query)
    return app.run()


def response(client, n=28, domain="STEM", cutoff="2026-08-13"):
    meta = core.validate_metadata(client.get("/metadata").json())
    snapshot = next(row for row in core.eligible_snapshots(meta, domain, n) if row["as_of"] == cutoff)
    request = core.request_body(meta, snapshot, n)
    return core.validate_forecast(core.api_json(client, "POST", "/forecast", json=request), request, meta)


@pytest.mark.parametrize("domain", core.DOMAINS)
@pytest.mark.parametrize("n", [1, 7, 28, 29, 56])
def test_every_eligible_cutoff_matches_frozen_API_and_export(client, domain, n):
    meta = core.validate_metadata(client.get("/metadata").json())
    with ZipFile(ROOT / "data/responses.zip") as archive:
        for snapshot in core.eligible_snapshots(meta, domain, n):
            body = response(client, n, domain, snapshot["as_of"])
            origin = int((pd.Timestamp(snapshot["as_of"]) - core.ANCHOR).days)
            saved = json.loads(archive.read(f"{snapshot['protocol']}/{origin}/{domain}/{n}.json"))
            assert {key: value for key, value in body.items() if key != "request_id"} == saved
            daily = list(csv.DictReader(io.StringIO(ui.forecast_csv(body).decode())))
            weekly = list(csv.DictReader(io.StringIO(ui.forecast_csv(body, True).decode())))
            assert len(daily) == n
            assert [float(row["Expected Enrollments"]) for row in daily] == [row["point"] for row in saved["predictions"]]
            assert [float(row["Expected Enrollments"]) for row in weekly] == [row["point_sum"] for row in saved["weekly_predictions"]]
            for source, exported in zip(saved["predictions"], daily):
                assert source["date"] == exported["Date"]
                assert source["interval_status"] == exported["Interval Status"]
                assert exported["Lower Bound"] == ("" if source["lower"] is None else str(source["lower"]))
                assert exported["Units"] == saved["units"]
            assert sum(int(row["Covered Days"]) for row in weekly) == n


@pytest.mark.parametrize("domain", core.DOMAINS)
@pytest.mark.parametrize("n", [1, 7, 28, 29, 56])
def test_overview_renders_business_metrics_and_exact_selected_forecast(client, domain, n):
    app = render(client, domain=domain, horizon=str(n), as_of="2026-08-13")
    assert not app.exception and not app.error
    body = response(client, n, domain)
    total = sum(row["point"] for row in body["predictions"])
    assert [metric.label for metric in app.metric] == ["Expected enrollments", "Average daily enrollments", "Forecast period"]
    assert app.metric[0].value == f"{total:,.0f}"
    assert app.metric[1].value == f"{total/n:,.1f}"
    assert len(app.get("vega_lite_chart")) == 1
    assert app.selectbox(key="category").value == domain
    assert not app.checkbox
    assert not any(panel.label == "Advanced settings" for panel in app.expander)
    assert not any("Data version:" in item.value or "Model version:" in item.value for item in app.caption)


@pytest.mark.parametrize("domain", core.DOMAINS)
@pytest.mark.parametrize("cutoff", ["2025-03-25", "2026-08-13"])
def test_N1_point_bounds_and_unavailable_state_are_faithful(client, domain, cutoff):
    body = response(client, 1, domain, cutoff)
    history = legacy.history(ROOT, body)
    daily, weekly = core.plot_frames(history, body)
    spec = charts.daily_chart(history, daily, cutoff).to_dict()
    assert spec["layer"][-1]["mark"]["type"] == "point"
    points = spec["datasets"][spec["layer"][-1]["data"]["name"]]
    assert points[0]["point"] == body["predictions"][0]["point"]
    bounds = spec["datasets"][spec["layer"][-2]["data"]["name"]]
    if body["interval_status"] == "UNAVAILABLE":
        assert not bounds
        assert "Not available" in ui.details_table(daily, weekly, False)["Lower bound"].tolist()
    else:
        assert bounds[0]["lower"] == body["predictions"][0]["lower"]
        assert bounds[0]["upper"] == body["predictions"][0]["upper"]
    assert weekly["partial"].tolist() == [True]
    assert weekly.lower.isna().all()


def test_strict_rejection_clears_results_and_recovers(client):
    app = render(client, page="forecast", as_of="2026-08-13", horizon="28", strict="1")
    assert not app.exception and len(app.error) == 1
    assert "calibrated forecast range that is not available" in app.error[0].value
    assert not app.metric and not app.get("vega_lite_chart") and not app.checkbox
    assert app.query_params["strict"] == "1"
    app.button(key="show_available_forecast").click().run()
    body = response(client)
    assert not app.exception and not app.error
    assert app.metric[0].value == f"{sum(row['point'] for row in body['predictions']):,.0f}"
    assert app.query_params["strict"] == "0"


@pytest.mark.parametrize("domain", core.DOMAINS)
@pytest.mark.parametrize("n,cutoff", [(1, "2025-03-25"), (28, "2026-08-13"), (56, "2026-08-13")])
def test_model_review_switches_saved_scores_and_keeps_forecast_model(client, domain, n, cutoff):
    app = render(client, page="models", domain=domain, horizon=str(n), as_of=cutoff)
    body = response(client, n, domain, cutoff)
    comparison, _ = artifacts.metrics(ROOT, body["protocol"], domain)
    assert app.selectbox(key="review_model").options == list(pages.MODEL_NAMES.values())
    for model in pages.MODEL_NAMES:
        app.selectbox(key="review_model").select(model).run()
        assert not app.exception and not app.error
        row = comparison.loc[comparison.model == model].iloc[0]
        assert [metric.value for metric in app.metric] == [f"{row.mae:,.2f}", f"{row.rmse:,.2f}", f"{row.mape:,.2f}%"]
        assert len(app.dataframe[0].value) == 4
        assert not app.checkbox
        assert not any(panel.label in ("Advanced settings", "Technical details & reproducibility") for panel in app.expander)
        if model == "HistGradientBoostingRegressor_fixed_seed42":
            assert any("Open Forecast Overview" in item.value for item in app.info)
        else:
            assert [item.value for item in app.info] == ["This demo has evaluation scores for this model, but no forecast ranges to display."]
    app.radio(key="page").set_value("Forecast Overview").run()
    assert not app.exception and not app.error
    assert app.metric[0].value == f"{sum(row['point'] for row in body['predictions']):,.0f}"
    app.radio(key="page").set_value("Model Performance").run()
    assert not app.exception and not app.error
    assert app.selectbox(key="review_model").value == "seasonal_naive_7"


@pytest.mark.parametrize("domain", core.DOMAINS)
@pytest.mark.parametrize("length", [28, 56])
def test_evaluation_period_filters_all_model_scores_and_comparisons(client, domain, length):
    app = render(client, page="models", domain=domain, horizon=str(length), as_of="2025-03-25")
    assert not app.exception and not app.error
    assert {item.label for item in app.selectbox} == {"Category", "Test length", "Test period", "Model to review"}
    _, origins = artifacts.metrics(ROOT, f"H{length}", domain)
    assert not any("2025" in option for option in app.selectbox(key=f"evaluation_period_H{length}").options)
    scores = []
    for origin in origins:
        app.selectbox(key=f"evaluation_period_H{length}").select(origin).run()
        saved, _ = artifacts.metrics(ROOT, f"H{length}", domain, origin)
        for model in pages.MODEL_NAMES:
            app.selectbox(key="review_model").select(model).run()
            row = saved.loc[saved.model == model].iloc[0]
            assert not app.exception and not app.error
            assert [metric.value for metric in app.metric] == [f"{row.mae:,.2f}", f"{row.rmse:,.2f}", f"{row.mape:,.2f}%"]
            assert app.dataframe[0].value["MAE"].tolist() == saved.mae.tolist()
        scores.append(app.metric[0].value)
    if length == 28:
        assert len(set(scores)) == 2
    app.selectbox(key="evaluation_length").select(56 if length == 28 else 28).run()
    assert not app.exception and not app.error


def test_weekly_switch_uses_approved_aggregate_bounds_and_partial_week(client):
    app = render(client, horizon="8", as_of="2026-08-13")
    app.button_group(key="chart_view").set_value("Weekly").run()
    assert not app.exception and not app.error
    body = response(client, 8)
    table = app.dataframe[0].value
    assert table["Covered days"].tolist() == [7, 1]
    assert table["Expected enrollments"].tolist() == [row["point_sum"] for row in body["weekly_predictions"]]
    assert table["Lower bound"].tolist()[-1] == "Not available"
    assert any("Week 1 starts on 14 Aug 2026." in item.value and "The last week includes 1 day." in item.value for item in app.caption)
    spec = charts.weekly_chart(pd.DataFrame(body["weekly_predictions"])).to_dict()
    bounds = spec["datasets"][spec["layer"][1]["data"]["name"]]
    assert len(bounds) == 1 and bounds[0]["lower"] == body["weekly_predictions"][0]["lower"]


def test_actual_Streamlit_entrypoint(client, monkeypatch):
    monkeypatch.setattr(httpx, "Client", lambda **kwargs: nullcontext(client))
    app = AppTest.from_file(str(ROOT / "deploy/task303/frontend.py"), default_timeout=30).run()
    assert not app.exception and not app.error
    assert app.title[0].value == "Forecast Overview"
    assert len(app.metric) == 3


def test_navigation_preserves_selection_and_all_five_pages_render(client):
    app = render(client, domain="Social Sciences", horizon="29", as_of="2026-08-13")
    expected = app.metric[0].value
    for page in ["Data & Insights", "Model Performance", "Monitoring", "Business Planning", "Forecast Overview"]:
        app.radio(key="page").set_value(page).run()
        assert not app.exception and not app.error, (page, list(app.exception), list(app.error))
        assert app.title[0].value == page
    assert app.selectbox(key="category").value == "Social Sciences"
    assert app.number_input(key="custom_horizon").value == 29
    assert app.query_params["as_of"] == "2026-08-13"
    assert app.metric[0].value == expected


def test_horizon_and_category_controls_refresh_validated_results(client):
    app = render(client, horizon="28", as_of="2026-08-13")
    app.selectbox(key="horizon_preset").select(56).run()
    app.selectbox(key="category").select("Social Sciences").run()
    body = response(client, 56, "Social Sciences")
    assert not app.exception and not app.error
    assert app.metric[0].value == f"{sum(row['point'] for row in body['predictions']):,.0f}"


class BrokenClient:
    def request(self, *args, **kwargs):
        raise httpx.ConnectError("Private diagnostic must not appear in the interface")


@pytest.mark.parametrize("category", ["All categories", *core.DOMAINS])
def test_illustrative_plan_filters_saved_places_and_outcomes(category):
    report = artifacts.document(ROOT, "planning")
    app = render(BrokenClient(), page="planning", domain="Social Sciences", horizon="29", as_of="2026-09-10", strict="1")
    app.selectbox(key="planning_category").select(category).run()
    domains = core.DOMAINS if category == "All categories" else [category]
    assert {item.label for item in app.selectbox} == {"Category", "Week"}
    assert "Illustrative plan" in app.info[0].value
    for start in ["All weeks", *[week["start_date"] for week in report["weeks"]]]:
        app.selectbox(key="planning_week").select(start).run()
        weeks = [week for week in report["weeks"] if start == "All weeks" or week["start_date"] == start]
        selected = [(week, domain, week["teams"][domain]) for week in weeks for domain in domains]
        actual = [row for row in report["retrospective_capacity"]["rows"] if row["domain"] in domains and row["week_start"] in {week["start_date"] for week in weeks}]
        assert not app.exception and not app.error and not app.checkbox
        assert [metric.value for metric in app.metric] == [
            f"{len({week['start_date'] for week, _, team in selected if team['additional_instructors']})} / {len(weeks)}",
            f"{sum(team['capacity_after_staffing'] - team['existing_capacity'] for _, _, team in selected):,}",
            f"{sum(row['shortfall'] > 0 for row in actual)} / {len(actual)}",
            f"{sum(row['shortfall'] for row in actual):,}"]
        assert app.dataframe[0].value["Expected registrations"].tolist() == [float(team["point"]) for _, _, team in selected]
        assert app.dataframe[1].value["Extra places"].tolist() == [team["capacity_after_staffing"] - team["existing_capacity"] for _, _, team in selected]
        assert app.dataframe[1].value["Planned places"].tolist() == [team["capacity_after_staffing"] for _, _, team in selected]
        assert app.dataframe[0].value["Places still needed"].tolist() == [float(team["existing_deficit"]) for _, _, team in selected]
        assert app.dataframe[2].value["Places still needed"].tolist() == [row["shortfall"] for row in actual]
        displayed = " ".join([item.value for item in [*app.markdown, *app.caption, *app.info, *app.warning]] + [metric.label for metric in app.metric] + [str(col) for table in app.dataframe for col in table.value.columns]).lower()
        assert not any(word in displayed for word in ["cost", "budget", "marketing", "vnd", "staff", "shortfall"])
    app.radio(key="page").set_value("Data & Insights").run()
    app.radio(key="page").set_value("Business Planning").run()
    assert not app.exception and not app.error
    assert app.selectbox(key="planning_category").value == category
    assert app.selectbox(key="planning_week").value == "2026-09-04"


def test_api_failure_and_invalid_query_never_show_stale_or_fabricated_values(client):
    app = render(BrokenClient())
    assert not app.exception and "temporarily unavailable" in app.error[0].value
    assert not app.metric and not app.get("vega_lite_chart")
    assert all("Private diagnostic" not in item.value for item in app.error)
    app = render(client, domain="ALL_DOMAINS", horizon="57")
    assert not app.exception and app.error and not app.metric
    app = render(client, as_of="2026-12-19", horizon="28")
    assert not app.exception and app.error and not app.metric


def test_metadata_drift_is_rejected_before_forecast_request(client):
    class WrongVersion:
        def request(self, method, path, **kwargs):
            assert path == "/metadata"
            data = deepcopy(client.get(path).json())
            data["data_version"] = "0" * 64
            return httpx.Response(200, json=data)
    app = render(WrongVersion())
    assert not app.exception and app.error and not app.metric


def test_readiness_failure_does_not_label_model_quality_as_healthy():
    app = render(BrokenClient(), page="monitoring")
    assert not app.exception and not app.error and not app.success
    assert any("temporarily unavailable" in row.value for row in app.warning)
    assert any("Demo replay" in row.value for row in app.caption)


@pytest.mark.parametrize("domain", core.DOMAINS)
def test_monitoring_quality_and_alerts_match_saved_replay(client, domain):
    app = render(client, page="monitoring")
    app.selectbox(key="monitoring_category").select(domain).run()
    report = artifacts.document(ROOT, "monitoring")
    last = [row for row in report["windows"] if row["series_id"] == domain][-1]
    alerts = [row for row in report["alerts"] if row["series_id"] == domain]
    assert not app.exception and not app.error
    assert [item.value for item in app.metric] == [f"{last['mae']:.2f}", f"{last['mape_pct']:.2f}%", str(last["n_pairs"])]
    assert app.success and "service is responding" in app.success[0].value
    table = app.dataframe[0].value
    assert len(table) == len(alerts)
    assert table["Recorded error"].tolist() == [f"{row['value']:.2f}" + ("%" if row["metric"] == "mape" else " enrollments/day") for row in alerts]
    assert table["Alert threshold"].tolist() == [f"{row['threshold']:.2f}" + ("%" if row["metric"] == "mape" else " enrollments/day") for row in alerts]
    assert any("11 Sep 2026 – 08 Oct 2026" in item.value for item in app.caption)
    assert any("56 current samples" in item.value and "at least 100" in item.value for item in app.caption)
    assert [tab.label for tab in app.tabs] == ["Error trend", "Forecast vs. observed"]
    assert any(panel.label == "How alerts work" and not panel.proto.expanded for panel in app.expander)
    app.button(key="check_service").click().run()
    assert not app.exception and app.success
    assert len(app.dataframe[0].value) == len(alerts)


def serving_copy(tmp_path):
    doc = release.verify(ROOT, PIN)
    for name in [release.MANIFEST, *(item["path"] for item in doc["files"])]:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    return tmp_path


def test_corrupt_release_fails_closed_before_any_API_access(tmp_path):
    root = serving_copy(tmp_path)
    with (root / "data/history.parquet").open("ab") as stream:
        stream.write(b"damaged")
    app = render(BrokenClient(), root)
    assert not app.exception and "Verified forecast data" in app.error[0].value
    assert not app.metric and not app.get("vega_lite_chart")


def test_missing_research_reports_keep_forecast_working_and_show_honest_empty_state(client, tmp_path):
    root = serving_copy(tmp_path)
    app = render(client, root)
    assert not app.exception and not app.error and app.metric
    app.radio(key="page").set_value("Data & Insights").run()
    assert not app.exception and not app.error
    assert any("Results are not available" in item.value for item in app.info)
    app.radio(key="page").set_value("Business Planning").run()
    assert not app.exception and not app.error and not app.metric
    assert any("illustrative plan is not available" in item.value for item in app.info)
    app.radio(key="page").set_value("Model Performance").run()
    assert not app.exception and not app.error
    assert any("Results are not available" in item.value for item in app.info)


def test_report_integrity_and_evaluation_cohorts():
    for name in artifacts.PINS:
        assert artifacts.read(ROOT, name)
    for protocol in ["H28", "H56"]:
        for domain in core.DOMAINS:
            table, origins = artifacts.metrics(ROOT, protocol, domain)
            assert len(table) == 4 and table.category.eq(domain).all() and table.protocol.eq(protocol).all()
            assert origins == ([955, 983] if protocol == "H28" else [955])


def test_original_pinned_release_is_unchanged():
    assert release.verify(ROOT, PIN)["actual_interval_statuses"] == ["EXPLORATORY", "UNAVAILABLE"]
    assert release.sha256(ROOT / release.MANIFEST) == PIN
