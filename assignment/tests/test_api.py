"""TASK301 in-process ASGI tests. No fitting/scoring/final-test execution."""
from copy import deepcopy
import json
import math
import os
from pathlib import Path
import time

from fastapi.testclient import TestClient
import numpy as np
import pytest

from src.api import app as api
from src.features import build as fe
from src.models import intervals as it, ml
from src.evaluation import splits as sp, metrics as met

ROOT=Path(__file__).resolve().parents[1]


def payload(n=28,cat="STEM",origin=955,**extra):
    return dict(grouping=dict(level="published_domain",code=cat),as_of=sp.index_day(origin).date().isoformat(),horizon_days=n,**extra)


@pytest.fixture(scope="session")
def store():return api.ForecastStore.from_root(ROOT)


@pytest.fixture(scope="session")
def client(store):
    with TestClient(api.create_app(store)) as c:yield c


def clone(store):return api.ForecastStore(store.catalog,store.calibration,store.metadata)


def assert_error(response,status,code):
    assert response.status_code==status
    body=response.json()
    assert set(body)=={"error_code","message","request_id","provenance","details"}
    assert body["error_code"]==code and body["request_id"]==response.headers["x-request-id"]
    assert "/Users/" not in json.dumps(body)


@pytest.mark.parametrize("n",[1,7,8,27,28,29,55,56])
@pytest.mark.parametrize("cat",list(fe.MEMBERS))
def test_E301_API02_API05_N_days_order_bounds_versions_week_sums(client,n,cat):
    response=client.post("/forecast",json=payload(n,cat),headers={"X-Request-ID":"deterministic-case"})
    assert response.status_code==200,response.text
    body=response.json();assert body["horizon_days"]==n and len(body["predictions"])==n
    assert body["protocol"]==("H28" if n<=28 else "H56")
    assert body["interval_status"]=="EXPLORATORY" and body["interval_level"] is None
    assert body["module_domain_mapping_version"]==fe.MAPPING_VERSION
    assert body["provenance"]["published_domain_source"]==fe.DOMAIN_SOURCE
    assert body["provenance"]["target"]=="SYNTHETIC" and body["training_cutoff"]==payload()["as_of"]
    assert body["data_version"] and body["generator_version"] and body["model_version"]
    points=body["predictions"]
    assert [p["date"] for p in points]==[sp.index_day(955+d).date().isoformat() for d in range(1,n+1)]
    assert [p["horizon_day"] for p in points]==list(range(1,n+1))
    for point in points:
        assert math.isfinite(point["point"]) and point["point"]>=0
        assert isinstance(point["lower"],int) and isinstance(point["upper"],int)
        assert 0<=point["lower"]<=point["point"]<=point["upper"]
        evidence=point["calibration_evidence"]
        assert evidence["calibration_max_label"]<=955 and evidence["calibration_max_label"]<956
        assert evidence["candidate_origin_blocks"]==(18 if n<=28 else 7)
        assert evidence["coverage_ci_status"]==api.CI
    weeks=body["weekly_predictions"]
    assert sum(w["covered_days"] for w in weeks)==n
    assert sum(w["point_sum"] for w in weeks)==pytest.approx(sum(p["point"] for p in points))
    for i,week in enumerate(weeks):
        assert week["point_sum"]==sum(p["point"] for p in points[7*i:7*i+7])
        if week["partial"]:
            assert week["covered_days"]<7 and week["lower"] is None and week["upper"] is None
        else:assert week["calibration_evidence"]["aggregate_scope"].split(":")[2]=="week"


def test_API01_controlled_eligible_fixture_only_not_actual_certificate(store,monkeypatch):
    controlled=clone(store);errors=np.random.default_rng(99).normal(size=200)
    def band(point,h,o,cat,unit,pos):
        value=it.interval(float(point),errors,independence=True,credible_heldout=True)
        assert value["status"]=="CALIBRATED"
        return dict(lower=value["lower"],upper=value["upper"],interval_status=value["status"],
            interval_level=value["interval_level"],interval_method=it.POLICY["method"],
            calibration_evidence=dict(provenance="CONTROLLED_ELIGIBLE_TEST_FIXTURE_ONLY",independence="ASSERTED_FIXTURE"))
    monkeypatch.setattr(controlled,"band",band)
    with TestClient(api.create_app(controlled)) as c:
        r=c.post("/forecast",json=payload(interval_mode="require_calibrated"))
        assert r.status_code==200 and r.json()["interval_status"]=="CALIBRATED" and r.json()["interval_level"]==.9


@pytest.mark.parametrize("origin,count",[(449,0),(477,1),(505,2)])
def test_API03_early_asof_maturity_and_exploratory_minimum(client,origin,count):
    r=client.post("/forecast",json=payload(origin=origin));assert r.status_code==200
    body=r.json();assert len(body["predictions"])==28
    for p in body["predictions"]:
        assert p["calibration_evidence"]["n_raw"]==count
        if count<2:
            assert p["lower"] is None and p["upper"] is None and p["interval_method"] is None
            assert p["interval_status"]=="UNAVAILABLE"
        else:assert p["interval_status"]=="EXPLORATORY"


@pytest.mark.parametrize("n,origin",[(28,449),(28,477),(28,955),(56,955)])
def test_API04_API05_strict_only_409(client,n,origin):
    assert_error(client.post("/forecast",json=payload(n,origin=origin,interval_mode="require_calibrated")),409,"INSUFFICIENT_CALIBRATION")
    assert client.post("/forecast",json=payload(n,origin=origin)).status_code==200


def test_API07_mixed_per_day_and_strict_all_days(store):
    mixed=clone(store);del mixed.calibration["H28:STEM:daily:1"]
    with TestClient(api.create_app(mixed)) as c:
        r=c.post("/forecast",json=payload(8));assert r.status_code==200
        body=r.json();assert body["interval_status"]=="UNAVAILABLE" and body["interval_level"] is None
        assert body["predictions"][0]["lower"] is None and body["predictions"][0]["interval_method"] is None
        assert all(p["interval_status"]=="EXPLORATORY" and p["lower"] is not None for p in body["predictions"][1:])
        strict=c.post("/forecast",json=payload(8,interval_mode="require_calibrated"))
        assert_error(strict,409,"INSUFFICIENT_CALIBRATION")
        assert strict.json()["details"]["unsupported_days"]==list(range(1,9))


@pytest.mark.parametrize("n",[-1,0,57,28.0,True,"28",None])
def test_API06_invalid_horizons(client,n):
    assert_error(client.post("/forecast",json=payload(n)),422,"INVALID_REQUEST")


@pytest.mark.parametrize("date",["bad","2026-02-30","2026-08-13T12:00:00Z","2026-08-13T23:59:59.999999+07:00",None,955])
def test_invalid_asof(client,date):
    req=payload();req["as_of"]=date
    assert_error(client.post("/forecast",json=req),422,"INVALID_REQUEST")


@pytest.mark.parametrize("date",["2026-08-13","2026-08-13T23:59:59.999999Z","2026-08-13T23:59:59.999999999+00:00"])
def test_asof_normalization_and_default_horizon(client,date):
    request=payload();del request["horizon_days"];request["as_of"]=date
    r=client.post("/forecast",json=request)
    assert r.status_code==200 and r.json()["horizon_days"]==28 and r.json()["interval_status"]=="EXPLORATORY"


@pytest.mark.parametrize("level,code",[("course","AAA"),("course","CCC"),("SIM_CAT","STEM"),("published_domain","ALL_DOMAINS"),("published_domain","Unknown")])
def test_unsupported_grouping_no_module_to_domain_substitution(client,level,code):
    p=payload();p["grouping"]=dict(level=level,code=code)
    assert_error(client.post("/forecast",json=p),422,"UNSUPPORTED_GROUPING")


@pytest.mark.parametrize("origin,n",[(365,28),(421,28),(477,56),(954,28),(1012,28),(1095,56)])
def test_no_backdated_future_model_no_reserve_or_interpolation(client,origin,n):
    assert_error(client.post("/forecast",json=payload(n,origin=origin)),409,"INSUFFICIENT_POINT_HISTORY")


@pytest.mark.parametrize("field",["expected_model_version","expected_data_version","expected_mapping_version"])
def test_expected_version_mismatch(client,field):
    assert_error(client.post("/forecast",json=payload(**{field:"wrong-version"})),409,"VERSION_MISMATCH")


def test_expected_versions_match_and_mapping7of7(client):
    meta=client.get("/metadata");assert meta.status_code==200
    assert meta.json()["module_domain_mapping"]==fe.DOMAINS and len(meta.json()["snapshots"])==66
    first=client.post("/forecast",json=payload()).json()
    p=payload(expected_model_version=first["model_version"],expected_data_version=first["data_version"],expected_mapping_version=first["module_domain_mapping_version"])
    assert client.post("/forecast",json=p).status_code==200


@pytest.mark.parametrize("extra",[{"target":999},{"noise_component":10},{"expected_rate":100},{"params":{"random_state":99}},{"scenario_id":"OTHER"},{"interval_mode":"auto"}])
def test_no_user_targets_features_or_recipe_override(client,extra):
    assert_error(client.post("/forecast",json=payload(**extra)),422,"INVALID_REQUEST")


def test_malformed_json_404_405_uniform_errors(client):
    assert_error(client.post("/forecast",content="{broken",headers={"content-type":"application/json"}),422,"INVALID_REQUEST")
    assert_error(client.get("/forecast"),405,"METHOD_NOT_ALLOWED")
    assert_error(client.get("/unknown"),404,"NOT_FOUND")


def test_deterministic_response_and_copy_isolation(client,store):
    headers={"X-Request-ID":"fixed-id"}
    assert client.post("/forecast",json=payload(),headers=headers).content==client.post("/forecast",json=payload(),headers=headers).content
    p=api.ForecastRequest(**payload());a=store.forecast(p);a["predictions"][0]["point"]=-9
    assert store.forecast(p)["predictions"][0]["point"]>=0


def test_future_and_other_category_poison_do_not_change_earlier_response(store):
    changed=clone(store);p=api.ForecastRequest(**payload(origin=505))
    before=changed.forecast(p)
    for k,entries in changed.calibration.items():
        for row in entries:
            if row["max_label_index"]>505 or ":Social Sciences:" in k:row["error"]=float("nan")
    assert changed.forecast(p)==before


def test_future_trained_snapshot_is_rejected(store):
    changed=clone(store);changed.catalog[(28,955,"STEM")]["training_cutoff"]=983
    with pytest.raises(api.APIError,match="No eligible"):changed.forecast(api.ForecastRequest(**payload()))


def test_health_separates_missing_model_and_liveness(tmp_path):
    with TestClient(api.create_app(root=tmp_path)) as c:
        assert c.get("/health/live").status_code==200
        assert_error(c.get("/health/ready"),503,"MODEL_UNAVAILABLE")
        assert_error(c.post("/forecast",json=payload()),503,"MODEL_UNAVAILABLE")


def test_post_startup_tamper_fails_closed(store,tmp_path):
    path=tmp_path/"artifact";path.write_text("verified")
    changed=clone(store);changed.root=tmp_path;changed.signatures={"artifact":api.fingerprint(path)}
    with TestClient(api.create_app(changed)) as c:
        assert c.get("/health/ready").status_code==200
        path.write_text("tampered")
        assert_error(c.get("/health/ready"),503,"SOURCE_INTEGRITY_CHANGED")
        assert_error(c.post("/forecast",json=payload()),503,"SOURCE_INTEGRITY_CHANGED")
        assert c.get("/health/live").status_code==200


def test_manifest_hash_mismatch_before_catalog_read(tmp_path):
    p=tmp_path/api.MANIFEST;p.parent.mkdir(parents=True)
    (tmp_path/"x").write_text("changed")
    p.write_text(json.dumps(dict(version=api.VERSION,input_hashes={"x":"0"*64})))
    with pytest.raises(it.IntervalError,match="HASH_MISMATCH"):api.ForecastStore.from_root(tmp_path)


def test_serving_calls_no_fit_predict_score_or_target_reader(client,monkeypatch):
    def forbidden(*a,**k):raise AssertionError("Forbidden training/evaluation/target I/O")
    monkeypatch.setattr(ml,"fit_history",forbidden)
    monkeypatch.setattr(ml.HistGradientBoostingRegressor,"fit",forbidden)
    monkeypatch.setattr(ml.HistGradientBoostingRegressor,"predict",forbidden)
    monkeypatch.setattr(met,"score_common",forbidden)
    monkeypatch.setattr(ml.pq,"read_table",forbidden)
    assert client.post("/forecast",json=payload(56)).status_code==200
    manifest=json.loads((ROOT/api.MANIFEST).read_text())
    assert not any(p.endswith('final-forecasts.csv') or p.endswith('final-metrics.csv') for p in manifest['input_hashes'])


def test_all_eligible_snapshots_chronology_and_finite_contract(store):
    for (h,o,cat),snapshot in store.catalog.items():
        result=store.forecast(api.ForecastRequest(**payload(h,cat,o)))
        assert len(result["predictions"])==h and result["interval_status"] in ("EXPLORATORY","UNAVAILABLE")
        assert snapshot["training_cutoff"]==o>=sp.PROTOCOLS[h].freeze
        assert all(p["calibration_evidence"]["calibration_max_label"] is None or
            p["calibration_evidence"]["calibration_max_label"]<=o for p in result["predictions"])


def test_E010_actual_warm_p95_and_raw_receipt(client,tmp_path):
    payloads=[payload(28),payload(56,"Social Sciences")]
    for p in payloads:assert client.post("/forecast",json=p).status_code==200
    timings=[]
    for i in range(50):
        start=time.perf_counter();response=client.post("/forecast",json=payloads[i%2])
        timings.append(time.perf_counter()-start);assert response.status_code==200
    p95=float(np.quantile(timings,.95));assert p95<2.
    evidence=Path(os.environ.get("TASK301_EVIDENCE_DIR",str(tmp_path)))
    (evidence/"warm-smoke.json").write_text(json.dumps(dict(status="PASS",requests=50,
        concurrency=1,transport="IN_PROCESS_REAL_FASTAPI_ASGI_TESTCLIENT",seconds=timings,p95_seconds=p95,
        threshold_seconds=2.,cold_start_excluded=True,production_SLA=False),indent=2)+'\n')


def test_protected148_unchanged_and_original_context_replay_guard():
    pins=json.loads((ROOT/'reports/task301-checks/protected-before.json').read_text())
    assert len(pins)==148
    it.verify_pins(ROOT,pins)
    assert it.load_recipe(ROOT,ROOT/it.RECIPE)["selection"]["model"]==ml.MODEL
