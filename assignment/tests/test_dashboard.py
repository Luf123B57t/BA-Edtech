"""Focused TASK302: actual frozen API responses, Streamlit AppTest, toy negatives."""
from copy import deepcopy
import json
from pathlib import Path

from fastapi.testclient import TestClient
import httpx
import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from app import dashboard as ui
from deploy.task303 import api as demo_api, release
from src.api.app import ForecastStore
from src.models import intervals as it

ROOT=Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def api_client():
    stage = ROOT / "build/task303-release-v3"
    pin = release.sha256(stage / release.MANIFEST)
    with TestClient(demo_api.create_app(stage, pin)) as client:
        yield client


@pytest.fixture(scope="session")
def metadata(api_client):return ui.validate_metadata(ui.api_json(api_client,"GET","/metadata"))


def actual(api_client,metadata,n=28,cat="STEM",date="2026-08-13",strict=False):
    snapshot=next(s for s in ui.eligible_snapshots(metadata,cat,n) if s["as_of"]==date)
    request=ui.request_body(metadata,snapshot,n,strict)
    response=ui.api_json(api_client,"POST","/forecast",json=request)
    return ui.validate_forecast(response,request,metadata),request


@pytest.mark.parametrize("n",[1,7,8,28,29,55,56])
@pytest.mark.parametrize("cat",ui.DOMAINS)
def test_actual_API_N_days_daily_weekly_interval_alignment(api_client,metadata,n,cat):
    response,request=actual(api_client,metadata,n,cat)
    history=ui.load_history(ROOT,response)
    daily,weekly=ui.plot_frames(history,response)
    assert len(history)==90 and len(daily)==n and len(weekly)==int(np.ceil(n/7))
    assert history.date.max()<daily.date.min() and history.attrs["semantic_label_read_max_index"]==955
    assert daily.point.tolist()==[p["point"] for p in response["predictions"]]
    assert weekly.point_sum.sum()==pytest.approx(daily.point.sum())
    assert weekly.covered_days.sum()==n
    assert response["interval_status"]=="EXPLORATORY" and response["interval_level"] is None
    daily_spec=ui.daily_chart(history,daily,response["training_cutoff"]).to_dict()
    assert len(daily_spec["layer"])==3
    assert len(ui.weekly_chart(weekly).to_dict()["layer"])==2


@pytest.mark.parametrize("damage",["mapping","mapping_version","source","empty","duplicate","futurecutoff","domain","date"])
def test_metadata_fail_closed(metadata,damage):
    bad=deepcopy(metadata)
    if damage=="mapping":bad["module_domain_mapping"]["AAA"]="STEM"
    elif damage=="mapping_version":bad["module_domain_mapping_version"]="CSV"
    elif damage=="source":bad["published_domain_source"]="courses.csv"
    elif damage=="empty":bad["snapshots"]=[]
    elif damage=="duplicate":bad["snapshots"].append(bad["snapshots"][0])
    elif damage=="futurecutoff":bad["snapshots"][0]["training_cutoff"]="2026-12-31"
    elif damage=="domain":bad["snapshots"][0]["published_domain"]="SIM_CAT"
    else:bad["snapshots"][0]["as_of"]="bad-date"
    with pytest.raises(ui.DashboardError):ui.validate_metadata(bad)


@pytest.mark.parametrize("cat,n",[("CCC",28),("ALL_DOMAINS",28),("STEM",0),("STEM",57),("STEM",True),("STEM",28.0)])
def test_domain_horizon_and_exact_asof(metadata,cat,n):
    with pytest.raises(ui.DashboardError):ui.eligible_snapshots(metadata,cat,n)


@pytest.mark.parametrize("damage",["missing","date","order","negative","nan","futureactual","badbounds","nullbounds","level","header","futurecal","futuremodel","version","weeklysum","weeklypartial","provenance"])
def test_forecast_parser_rejects_fabrication_and_drift(api_client,metadata,damage):
    body,request=actual(api_client,metadata,8);bad=deepcopy(body);point=bad["predictions"][0]
    if damage=="missing":bad["predictions"].pop()
    elif damage=="date":point["date"]=request["as_of"]
    elif damage=="order":point["horizon_day"]=2
    elif damage=="negative":point["point"]=-1
    elif damage=="nan":point["point"]=float("nan")
    elif damage=="futureactual":point["actual"]=100
    elif damage=="badbounds":point["lower"]=10000000
    elif damage=="nullbounds":point["lower"]=None
    elif damage=="level":point["interval_level"]=.9
    elif damage=="header":bad["interval_status"]="CALIBRATED"
    elif damage=="futurecal":point["calibration_evidence"]["calibration_max_label"]=956
    elif damage=="futuremodel":bad["training_cutoff"]="2026-12-31"
    elif damage=="version":bad["data_version"]="0"*64
    elif damage=="weeklysum":bad["weekly_predictions"][0]["point_sum"]+=1
    elif damage=="weeklypartial":bad["weekly_predictions"][-1]["partial"]=False
    else:bad["provenance"]["target"]="OBSERVED"
    with pytest.raises(ui.DashboardError):ui.validate_forecast(bad,request,metadata)


def test_unavailable_real_and_mixed_null_no_band_bridge(api_client,metadata):
    body,req=actual(api_client,metadata,date="2025-03-25")
    assert body["interval_status"]=="UNAVAILABLE" and all(p["lower"] is None for p in body["predictions"])
    daily,_=ui.plot_frames(ui.load_history(ROOT,body),body)
    assert daily.lower.notna().sum()==0
    mixed,req=actual(api_client,metadata,n=8)
    p=mixed["predictions"][3];p.update(lower=None,upper=None,interval_status="UNAVAILABLE",interval_method=None)
    mixed["interval_status"]="UNAVAILABLE";ui.validate_forecast(mixed,req,metadata)
    daily,_=ui.plot_frames(ui.load_history(ROOT,mixed),mixed)
    assert daily.loc[2,"band_segment"]!=daily.loc[4,"band_segment"]
    assert daily.lower.notna().sum()==7


@pytest.mark.parametrize("n",[28,56])
def test_default_and_strict_actual_API(api_client,metadata,n):
    assert actual(api_client,metadata,n)[0]["interval_status"]=="EXPLORATORY"
    with pytest.raises(ui.DashboardError) as exc:actual(api_client,metadata,n,strict=True)
    assert exc.value.status==409 and exc.value.code=="INSUFFICIENT_CALIBRATION"


class ResponseClient:
    def __init__(self,meta=None,body=None,status=200,error=None):self.meta=meta;self.body=body;self.status=status;self.error=error
    def request(self,method,path,**kwargs):
        if self.error:raise self.error
        if path=="/metadata":return httpx.Response(200,json=self.meta)
        return httpx.Response(self.status,json=self.body)


@pytest.mark.parametrize("status",[409,422,503,500])
def test_HTTP_errors(status):
    with pytest.raises(ui.DashboardError) as exc:ui.api_json(ResponseClient(body={"error_code":"EXPECTED_ERROR"},status=status),"POST","/forecast")
    assert exc.value.status==status


def test_API_unavailable_and_nonjson():
    with pytest.raises(ui.DashboardError,match="Không kết nối"):ui.api_json(ResponseClient(error=httpx.ConnectError("fixture")),"GET","/metadata")
    class NonJSON:
        def request(self,*a,**k):return httpx.Response(200,text="<html>wrong</html>")
    with pytest.raises(ui.DashboardError,match="JSON"):ui.api_json(NonJSON(),"GET","/metadata")


@pytest.mark.parametrize("url",["https://example.com:443","http://127.0.0.1","http://user:secret@localhost:8000","http://localhost:8000/other","http://127.0.0.1:8000?x=1"])
def test_no_external_network_or_credential_URL(url):
    with pytest.raises(ui.DashboardError):ui.local_api_url(url)


def test_history_predicate_before_target_IO_and_future_poison(api_client,metadata,monkeypatch):
    body,_=actual(api_client,metadata);original=ui.pq.read_table;seen=[]
    def bounded(*args,**kwargs):
        seen.append(kwargs)
        assert ("time_index","<=",955) in kwargs["filters"]
        assert ("published_domain","=","STEM") in kwargs["filters"]
        assert set(kwargs["columns"])=={"scenario_id","published_domain","date","time_index","category_enrollments"}
        return original(*args,**kwargs)
    monkeypatch.setattr(ui.pq,"read_table",bounded)
    history=ui.load_history(ROOT,body);assert len(seen)==1 and history.date.le(pd.Timestamp(body["training_cutoff"])).all()
    future=history.copy();future.loc[future.index[-1],"date"]=pd.Timestamp(body["training_cutoff"])+pd.Timedelta(days=1)
    with pytest.raises(ui.DashboardError):ui.plot_frames(future,body)


def test_history_version_mismatch_before_target_IO(api_client,metadata,monkeypatch):
    body,_=actual(api_client,metadata);body["data_version"]="0"*64
    def forbidden(*a,**k):raise AssertionError("Should reject before target read")
    monkeypatch.setattr(ui.pq,"read_table",forbidden)
    with pytest.raises(ui.DashboardError,match="SHA"):ui.load_history(ROOT,body)


def dashboard_script():
    import streamlit as st
    from app.dashboard import main
    main(client=st.session_state["_client"])


def render(client,**query):
    app=AppTest.from_function(dashboard_script,default_timeout=20)
    app.session_state["_client"]=client
    for key,value in query.items():app.query_params[key]=value
    return app.run()


def test_Streamlit_render_actual_API_selectors_charts_and_versions(api_client):
    app=render(api_client,as_of="2026-08-13",horizon="28")
    assert not app.exception and not app.error
    assert len(app.metric)==3 and app.metric[0].value=="28" and app.metric[2].value=="EXPLORATORY"
    assert len(app.get("vega_lite_chart"))==2
    assert any("Data version:" in c.value for c in app.caption)
    assert any("EXTERNAL_VERIFIED_PAPER_TABLE_1" in c.value for c in app.caption)
    assert app.selectbox[0].options==list(ui.DOMAINS)
    app.slider[0].set_value(56).run()
    assert not app.exception and app.metric[0].value=="56"
    app.selectbox[0].select("Social Sciences").run()
    assert not app.exception and not app.error and app.metric[0].value=="56"


def test_Streamlit_render_UNAVAILABLE_and_strict409_without_stale_values(api_client):
    app=render(api_client,as_of="2025-03-25")
    assert not app.exception and app.metric[2].value=="UNAVAILABLE"
    assert any("UNAVAILABLE" in i.value for i in app.info)
    app.checkbox[0].check().run()
    assert not app.exception and len(app.error)==1 and "INSUFFICIENT_CALIBRATION" in app.error[0].value
    assert len(app.metric)==0 and len(app.get("vega_lite_chart"))==0


def test_Streamlit_controlled_CALIBRATED_fixture_is_marked(api_client,metadata):
    body,req=actual(api_client,metadata);errors=np.random.default_rng(302).normal(size=200)
    for row in [*body["predictions"],*body["weekly_predictions"]]:
        point=row.get("point",row.get("point_sum"));band=it.interval(float(point),errors,independence=True,credible_heldout=True)
        assert band["status"]=="CALIBRATED"
        row.update(lower=band["lower"],upper=band["upper"],interval_status="CALIBRATED",interval_level=.9)
    body.update(interval_status="CALIBRATED",interval_level=.9)
    body["provenance"]["test_fixture"]="CONTROLLED_ELIGIBLE_UI_FIXTURE_ONLY"
    ui.validate_forecast(body,req,metadata)
    app=render(ResponseClient(metadata,body),as_of="2026-08-13")
    assert not app.exception and app.metric[2].value=="CALIBRATED"
    assert any("TEST FIXTURE" in e.value for e in app.error)


def test_Streamlit_empty_metadata_and_API_unavailable():
    empty=deepcopy({"module_domain_mapping":ui.MAPPING,"module_domain_mapping_version":ui.MAPPING_VERSION,
        "published_domain_source":ui.SOURCE,"data_version":"a"*64,"generator_version":"fixture","snapshots":[]})
    app=render(ResponseClient(empty));assert not app.exception and app.error and not app.metric
    app=render(ResponseClient(error=httpx.ConnectError("fixture")))
    assert not app.exception and "API_UNAVAILABLE" in app.error[0].value and not app.metric


def test_no_fit_score_calibration_or_final_test_execution(api_client,metadata,monkeypatch):
    from src.models import ml
    from src.evaluation import metrics
    def forbidden(*a,**k):raise AssertionError("Forbidden scientific execution")
    monkeypatch.setattr(ml,"fit_history",forbidden);monkeypatch.setattr(ml.HistGradientBoostingRegressor,"predict",forbidden)
    monkeypatch.setattr(metrics,"score_common",forbidden)
    response,_=actual(api_client,metadata);assert len(response["predictions"])==28
    text=(ROOT/"app/dashboard.py").read_text()
    assert "from src.models" not in text and "final-forecasts.csv" not in text and "actual" not in ui.load_history.__doc__.lower()
