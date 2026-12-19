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
from frontend import artifacts, charts, dashboard as ui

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
    assert app.checkbox(key="strict").value is False
    assert any(panel.label == "Advanced settings" and not panel.proto.expanded for panel in app.expander)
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
    app = render(client, as_of="2026-08-13", horizon="28")
    expected = app.metric[0].value
    app.checkbox(key="strict").check().run()
    assert not app.exception and len(app.error) == 1
    assert "Calibrated intervals are not available" in app.error[0].value
    assert not app.metric and not app.get("vega_lite_chart")
    app.checkbox(key="strict").uncheck().run()
    assert not app.exception and not app.error and app.metric[0].value == expected


def test_weekly_switch_uses_approved_aggregate_bounds_and_partial_week(client):
    app = render(client, horizon="8", as_of="2026-08-13")
    app.button_group(key="chart_view").set_value("Weekly").run()
    assert not app.exception and not app.error
    body = response(client, 8)
    table = app.dataframe[0].value
    assert table["Covered days"].tolist() == [7, 1]
    assert table["Expected enrollments"].tolist() == [row["point_sum"] for row in body["weekly_predictions"]]
    assert table["Lower bound"].tolist()[-1] == "Not available"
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
    assert any("Offline monitoring replay" in row.value for row in app.caption)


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
