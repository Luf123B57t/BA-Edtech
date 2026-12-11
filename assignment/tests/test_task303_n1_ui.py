"""N1 successor UI regression on saved real responses; no model or cloud calls."""
from datetime import date, timedelta
import importlib.util
import json
from pathlib import Path
from zipfile import ZipFile

from fastapi.testclient import TestClient
import pandas as pd
import pyarrow.parquet as pq
import pytest
from streamlit.testing.v1 import AppTest

from app import dashboard as original
from deploy.task303 import api, dashboard as entry, release

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / "build/task303-release-v2"
V3 = ROOT / "build/task303-release-v3"
PIN = release.sha256(V3 / "release-manifest.json")
spec = importlib.util.spec_from_file_location("task303_n1_candidate_core", V3 / "app/dashboard.py")
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)


def frames(category, n, origin=955):
    member = f"H{28 if n <= 28 else 56}/{origin}/{category}/{n}.json"
    with ZipFile(V3 / "data/responses.zip") as archive:
        body = json.loads(archive.read(member))
    history = pq.read_table(V3 / "data/history.parquet", filters=[
        ("published_domain", "=", category), ("time_index", ">=", origin - 89),
        ("time_index", "<=", origin)
    ]).to_pandas().sort_values("date").reset_index(drop=True)
    daily, weekly = candidate.plot_frames(history, body)
    assert len(daily) == n and len(history) == 90
    assert history.date.max() < daily.date.min()
    return body, history, daily, weekly


def data_for(chart, layer):
    return chart["datasets"][layer["data"]["name"]]


@pytest.mark.parametrize("category", ["STEM", "Social Sciences"])
@pytest.mark.parametrize("origin", [449, 955])
def test_N1_marker_and_only_API_bounds(category, origin):
    body, history, daily, weekly = frames(category, 1, origin)
    chart = candidate.daily_chart(history, daily, body["training_cutoff"]).to_dict()
    assert len(chart["layer"]) == 5
    point, bounds = chart["layer"][4], chart["layer"][3]
    assert point["mark"]["type"] == "point" and point["mark"]["filled"]
    assert bounds["mark"]["type"] == "rule"
    rows = data_for(chart, point)
    assert len(rows) == 1 and rows[0]["enrollments"] == body["predictions"][0]["point"]
    assert pd.Timestamp(rows[0]["date"]) == pd.Timestamp(body["predictions"][0]["date"])
    b = data_for(chart, bounds)
    if origin == 449:
        assert not b and body["interval_status"] == "UNAVAILABLE"
    else:
        assert len(b) == 1
        assert b[0]["lower"] == body["predictions"][0]["lower"]
        assert b[0]["upper"] == body["predictions"][0]["upper"]
        assert body["interval_status"] == "EXPLORATORY"
    assert weekly.covered_days.tolist() == [1]
    assert weekly["partial"].tolist() == [True]
    assert weekly.lower.isna().all() and weekly.upper.isna().all()


@pytest.mark.parametrize("category", ["STEM", "Social Sciences"])
@pytest.mark.parametrize("n", [2, 7, 8, 28, 29, 56])
def test_multiday_and_weekly_chart_specs_unchanged(category, n):
    body, history, daily, weekly = frames(category, n)
    assert candidate.daily_chart(history, daily, body["training_cutoff"]).to_dict() == original.daily_chart(
        history, daily, body["training_cutoff"]
    ).to_dict()
    assert candidate.weekly_chart(weekly).to_dict() == original.weekly_chart(weekly).to_dict()


def app_script():
    import os
    import importlib.util
    from pathlib import Path
    from fastapi.testclient import TestClient
    from deploy.task303 import api, dashboard as ui
    stage = Path(os.environ["TASK303_N1_STAGE"])
    spec = importlib.util.spec_from_file_location("task303_n1_apptest_core", stage / "app/dashboard.py")
    core = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(core)
    prior_core, prior_root = ui.core, ui.ROOT
    try:
        ui.core, ui.ROOT = core, stage
        with TestClient(api.create_app(stage, os.environ["TASK303_RELEASE_SHA256"])) as client:
            ui.main(client)
    finally:
        ui.core, ui.ROOT = prior_core, prior_root


@pytest.mark.parametrize("category,n,origin,strict,status", [
    ("STEM", 1, 955, False, "EXPLORATORY"),
    ("Social Sciences", 1, 449, False, "UNAVAILABLE"),
    ("STEM", 28, 955, False, "EXPLORATORY"),
    ("Social Sciences", 56, 955, False, "EXPLORATORY"),
    ("STEM", 1, 955, True, "INSUFFICIENT_CALIBRATION"),
])
def test_Streamlit_entry_with_frozen_API(monkeypatch, category, n, origin, strict, status):
    monkeypatch.setenv("TASK303_N1_STAGE", str(V3))
    monkeypatch.setenv("TASK303_RELEASE_SHA256", PIN)
    monkeypatch.setenv("TASK303_API_URL", "https://ba-enrollment-api.onrender.com")
    monkeypatch.setenv("TASK303_ALLOWED_API_ORIGINS", "https://ba-enrollment-api.onrender.com")
    app = AppTest.from_function(app_script, default_timeout=30)
    app.query_params.update(domain=category, horizon=str(n),
        as_of=(date(2024, 1, 1) + timedelta(days=origin)).isoformat(), strict=str(int(strict)))
    app.run()
    assert not app.exception
    assert any(entry.WARNING in w.value for w in app.warning)
    if strict:
        assert any(status in e.value for e in app.error)
        assert not app.metric and not app.get("vega_lite_chart")
    else:
        assert not app.error and len(app.get("vega_lite_chart")) == 2
        assert app.metric[0].value == str(n) and app.metric[2].value == status
        chart = json.loads(app.get("vega_lite_chart")[0].proto.spec)
        assert len(chart["layer"]) == (5 if n == 1 else 3)
        if n == 1:
            assert chart["layer"][4]["mark"]["type"] == "point"
        assert len(app.dataframe[1].value) == n


def test_release_only_dashboard_and_manifest_changed():
    old = release.verify(V2, "ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e")
    new = release.verify(V3, PIN)
    paths = [x["path"] for x in old["files"]] + ["release-manifest.json"]
    assert sorted(str(p.relative_to(V3)) for p in V3.rglob("*") if p.is_file() and "__pycache__" not in p.parts) == sorted(paths)
    assert [p for p in paths if release.sha256(V2 / p) != release.sha256(V3 / p)] == ["app/dashboard.py", "release-manifest.json"]
    for key in ["data_version", "recipe_sha256", "model_recipe_sha256", "source_hashes", "scientific_paths", "response_variants"]:
        assert new[key] == old[key]
    assert release.sha256(ROOT / "app/dashboard.py") == old["source_hashes"]["app/dashboard.py"]


def test_successor_rejects_parent_pin_and_preserves_API_payload():
    with pytest.raises(ValueError, match="RELEASE_MANIFEST_PIN_MISMATCH"):
        release.verify(V3, "ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e")
    with TestClient(api.create_app(V3, PIN)) as client:
        body = dict(grouping=dict(level="published_domain", code="STEM"), as_of="2026-08-13", horizon_days=1)
        got = client.post("/forecast", json=body)
        assert got.status_code == 200
        data = got.json()
        data.pop("request_id")
        with ZipFile(V2 / "data/responses.zip") as archive:
            assert data == json.loads(archive.read("H28/955/STEM/1.json"))
