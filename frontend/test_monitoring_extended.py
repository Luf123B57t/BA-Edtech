"""Monitoring-only Streamlit checks. No browser, screenshots or external HTTP."""

import pandas as pd
import pytest

from frontend import artifacts, monitoring
from frontend.test_regressions import ROOT, client, config, render


@pytest.mark.parametrize("domain", ("STEM", "Social Sciences"))
@pytest.mark.parametrize("review, count, available", [
    ("2026-08-14 23:59:00+00:00", 0, False),
    ("2026-11-22 23:59:00+00:00", 99, False),
    ("2026-11-23 23:59:00+00:00", 100, True),
    ("2026-12-04 23:59:00+00:00", 112, True),
])
def test_monitoring_watermarks_null_support_and_both_categories(client, domain, review, count, available):
    app = render(client, page="monitoring")
    app.selectbox(key="monitoring_category").select(domain)
    app.selectbox(key="monitoring_watermark").select(review).run()
    assert not app.exception and not app.error
    assert [m.label for m in app.metric] == ["Rolling MAE", "Rolling MAPE", "Data drift (PSI)"]
    assert [tab.label for tab in app.tabs] == ["Forecast Performance", "Data Drift", "Alerts & Actions"]
    psi_metric = next(m for m in app.metric if m.label == "Data drift (PSI)")
    assert (psi_metric.value != "Not available") == available
    assert any(f"Current samples: {count}" in c.value for c in app.markdown)
    table = app.dataframe[0].value
    assert set(table.Category) == {"STEM", "Social Sciences"}
    assert table["Current samples"].tolist() == [count, count]
    assert table["Reference samples"].tolist() == [112,112]
    if not available:
        assert psi_metric.value == "Not available"
        assert all(v == "Not available" for v in table.PSI)
        assert any("Insufficient data" in m.value for m in app.markdown)
    else:
        assert any("Drift detected" in m.value for m in app.markdown)
    assert any("Synthetic offline replay" in c.value for c in app.caption)
    if count == 0:
        assert all(m.value == "Not available" for m in app.metric)
        assert any("No observations have arrived" in i.value for i in app.info)
    report = artifacts.document(ROOT,"monitoring")
    expected = [a for a in report["alerts"] if a["series_id"] == domain and a["watermark"] <= review]
    assert len(app.dataframe[-1].value) == len(expected) if expected else len(app.dataframe) == 1


def test_psi_chart_keeps_missing_values_and_threshold():
    report = artifacts.document(ROOT,"monitoring")
    rows = pd.DataFrame([r for r in report["windows"] if r["series_id"] == "STEM"])
    spec = monitoring.psi_chart(rows, .2).to_dict()
    datasets = [row for values in spec["datasets"].values() for row in values]
    assert any(r.get("threshold") == .2 for r in datasets)
    missing = [r for r in datasets if r.get("psi_current_n", 999) < 100]
    assert missing and all(r["psi"] is None for r in missing)
    assert any(layer["mark"]["type"] == "rect" for layer in spec["layer"])


def test_unavailable_report_fails_closed_without_hiding_service_status(client, monkeypatch):
    def missing(*args):
        raise artifacts.ReportUnavailable("missing")
    monkeypatch.setattr(monitoring, "load_report", missing)
    app = render(client, page="monitoring")
    assert not app.exception and not app.error and app.success
    assert not app.metric
    assert any("Monitoring results are not available" in m.value for m in app.info)


def test_distribution_and_forecast_use_selected_arrivals(client):
    report = artifacts.document(ROOT,"monitoring")
    row = next(r for r in report["windows"] if r["series_id"] == "STEM" and r["psi_current_n"] == 99)
    spec = monitoring.distribution_chart(report,"STEM",row).to_dict()
    rows = [r for values in spec["datasets"].values() for r in values]
    assert sum(r["count"] for r in rows if r["distribution"] == "Current") == 99
    assert sum(r["count"] for r in rows if r["distribution"] == "Reference") == 112
    assert all(r["samples"] == 99 for r in rows if r["distribution"] == "Current")
    app = render(client,page="monitoring")
    app.selectbox(key="monitoring_watermark").select(row["watermark"]).run()
    assert not app.exception and len(app.get("vega_lite_chart")) == 5


@pytest.mark.parametrize("page", ("forecast", "data", "models", "planning"))
def test_other_pages_quick_navigation_only(client, page):
    app = render(client, page=page)
    assert not app.exception and not app.error
    assert app.radio(key="page").value != "Monitoring"
