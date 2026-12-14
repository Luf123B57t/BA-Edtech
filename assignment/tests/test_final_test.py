"""TASK208 fixtures only. Never opens actual workspace final labels or fits them."""
from pathlib import Path
import copy
import json

import numpy as np
import pandas as pd
import pytest

from src.evaluation import final_test as ft, metrics as met, splits as sp
from src.models import baselines as bs, classical as ets, ml, intervals as it
from src.features import build as fe

ROOT = Path(__file__).resolve().parents[1]


def checked():
    return dict(status="PREFLIGHT_PASS_NO_TEST_ACCESS", approvals=ft.APPROVALS,
        recipe_sha256="a"*64, source_hashes={}, protected_before_sha256={
            "reports/task207-closure/intervals-chronological.json":"b"*64,
            "reports/task207-closure/verification.json":"c"*64})


def toy(n=1012,cat="STEM"):
    i=np.arange(n,dtype=np.int64)
    frame=pd.DataFrame(dict(scenario_id="SIM_42_MAIN",published_domain=cat,
        date=pd.date_range(sp.ANCHOR,periods=n),time_index=i,
        event_known_at=pd.Timestamp("2023-01-01",tz="UTC"),member_count=4,
        category_enrollments=5+i%7+i//71))
    frame.event_known_at=frame.event_known_at.astype("datetime64[ns, UTC]")
    for flag in fe.FLAGS:frame[flag]=np.zeros(n,dtype=np.int64)
    return frame


def calibration():
    return {f"H{h}:{g}:{u}:{p}":[dict(origin=o,error=float(np.sin(j)*3+j/10),max_label_index=o+h)
        for j,o in enumerate(sp.PROTOCOLS[h].calibration)]
        for h in (28,56) for g in it.POLICY["groups"]
        for u,n in (("daily",h),("week",h//7)) for p in range(1,n+1)}


def aligned_fixture():
    labels=ft.expected_keys().assign(actual=2)
    forecasts=pd.concat([labels.drop(columns="actual").assign(model=m,prediction=1.) for m in met.MODELS],ignore_index=True)
    return forecasts,labels


def test_exact_geometry():
    assert len(ft.final_folds())==6 and len(ft.expected_keys())==224
    assert ft.expected_keys().groupby("protocol").size().to_dict()=={"H28":112,"H56":112}
    assert sorted({(f.horizon,f.origin) for f in ft.final_folds()})==[(28,955),(28,983),(56,955)]


@pytest.mark.parametrize("h,o",ft.WINDOWS)
@pytest.mark.parametrize("cat",list(fe.MEMBERS))
def test_authorized_exact_history_and_labels(h,o,cat):
    a=ft.ApprovedAccess(checked());a.advance(o)
    f=sp.Fold(h,"test",o,cat)
    a.authorize(f,"history");a.constructed.add((h,o));a.advance(o+h);a.authorize(f,"labels")


@pytest.mark.parametrize("change",["missing_A","missing_B","preflight"])
def test_approval_fail_closed(change):
    c=copy.deepcopy(checked())
    if change=="preflight":c["status"]="FAIL"
    else:del c["approvals"]["APPROVAL-208-"+("A" if change=="missing_A" else "B")]
    with pytest.raises(ValueError):ft.ApprovedAccess(c)


@pytest.mark.parametrize("h,stage,o",[(28,"test",1011),(56,"test",983),(28,"diagnostic",927),(28,"tuning",365)])
def test_unauthorized_window_stage(h,stage,o):
    a=ft.ApprovedAccess(checked())
    with pytest.raises(ValueError):a.authorize(sp.Fold(h,stage,o,"STEM"),"history")


@pytest.mark.parametrize("clock",[954,1012,1095,955.0])
def test_clock_rewind_and_reserve(clock):
    with pytest.raises(ValueError):ft.ApprovedAccess(checked()).advance(clock)


def test_labels_require_construction_maturity_and_correct_fit_clock():
    a=ft.ApprovedAccess(checked());f=sp.Fold(28,"test",955,"STEM")
    with pytest.raises(ValueError):a.authorize(f,"labels")
    a.constructed.add((28,955))
    with pytest.raises(ValueError):a.authorize(f,"labels")
    a.advance(983)
    with pytest.raises(ValueError):a.authorize(f,"history")
    a.authorize(f,"labels")


def test_io_guard_before_any_parquet_read(monkeypatch):
    def forbidden(*args,**kwargs):raise AssertionError("I/O before guard")
    monkeypatch.setattr(ft.pq,"read_table",forbidden)
    with pytest.raises(ValueError):ft.read_history(ROOT,sp.Fold(28,"test",983,"STEM"),ft.ApprovedAccess(checked()))


@pytest.mark.parametrize("damage",["missing_model","drop_row","duplicate","extra_origin","null","wrong_date","negative","nan","wrong_category"])
def test_strict_forecast_alignment(damage):
    f,y=aligned_fixture()
    if damage=="missing_model":f=f.loc[f.model.ne(ml.MODEL)]
    elif damage=="drop_row":f=f.iloc[1:]
    elif damage=="duplicate":f=pd.concat([f,f.iloc[:1]])
    elif damage=="extra_origin":f.loc[0,"origin"]=1012
    elif damage=="null":f.loc[0,"category"]=None
    elif damage=="wrong_date":f.loc[0,"target_date"]+=pd.Timedelta(days=1)
    elif damage=="negative":f.loc[0,"prediction"]=-1
    elif damage=="nan":f.loc[0,"prediction"]=np.nan
    else:f.loc[0,"category"]="SIM_CAT"
    with pytest.raises(ValueError):ft.align(f,y)


@pytest.mark.parametrize("damage",["missing","duplicate","extra","negative","fractional","nan"])
def test_strict_labels(damage):
    f,y=aligned_fixture()
    if damage=="missing":y=y.iloc[1:]
    elif damage=="duplicate":y=pd.concat([y,y.iloc[:1]])
    elif damage=="extra":y.loc[0,"origin"]=1012
    elif damage=="negative":y.loc[0,"actual"]=-1
    elif damage=="fractional":y=y.astype({"actual":"float64"});y.loc[0,"actual"]=.5
    else:y.loc[0,"actual"]=np.nan
    with pytest.raises(ValueError):ft.align(f,y)


def test_counts_metrics_paired_and_deterministic_csv():
    f,y=aligned_fixture();c=ft.align(f,y)
    assert len(c)==896
    scores=met.score_common(c)
    assert len(scores)==1424
    for r in scores:assert (r["mae"],r["rmse"],r["mape"])==(1.,1.,50.)
    pairs=met.paired_losses(c)
    assert len(pairs)==56 and all(r["delta_mae"]==0 and r["ties"]==r["n_pairs"] for r in pairs)
    assert ft.csv_bytes(c)==ft.csv_bytes(ft.align(f.sample(frac=1,random_state=7),y.sample(frac=1,random_state=8)))


@pytest.mark.parametrize("actual,pred,mae,rmse,mape,npos",[
    ([0,2],[4,4],3.,np.sqrt(10),100.,1),([0,0],[1,3],2.,np.sqrt(5),None,0),
    ([2,4],[2,2],1.,np.sqrt(2),25.,2)])
def test_metric_hand_arithmetic(actual,pred,mae,rmse,mape,npos):
    r=met.metric_values(actual,pred)
    assert r["mae"]==mae and r["rmse"]==pytest.approx(rmse) and r["mape"]==mape
    assert r["n_positive"]==npos and r["n_zero"]==len(actual)-npos


def test_paired_nonzero_origin_wins_and_losses():
    f,y=aligned_fixture()
    f.loc[f.model.eq(ml.MODEL)&f.origin.eq(955),"prediction"]=2.
    f.loc[f.model.eq(ml.MODEL)&f.origin.eq(983),"prediction"]=0.
    common=ft.align(f,y)
    rows=met.paired_losses(common)
    row=next(r for r in rows if r["scope"]=="protocol_micro" and r["protocol"]=="H28" and r["model"]==ml.MODEL)
    assert (row["origin_wins"],row["origin_losses"],row["origin_ties"])==(1,1,0)
    assert row["delta_mae"]==0 and (row["wins"],row["ties"],row["losses"])==(56,0,56)


@pytest.mark.parametrize("h,o",ft.WINDOWS)
def test_bands_mature_aggregate_and_status(h,o):
    cal=calibration();points={c:np.repeat(10.,h) for c in fe.MEMBERS}
    bands=ft.construct_bands(points,h,o,cal)
    assert len(bands)==3*(h+h//7)
    assert all(b["K"]==(18 if h==28 else 7) and b["status"]=="EXPLORATORY" for b in bands)
    assert all(b["constructed_as_of_index"]==o and b["calibration_max_label"]<956 for b in bands)
    assert next(b for b in bands if b["group"]=="ALL_DOMAINS" and b["unit"]=="week")["point"]==140.
    scored=ft.score_bands(bands,{c:np.repeat(10.,h) for c in fe.MEMBERS})
    assert all(b["covered"] and b["width"]==b["upper"]-b["lower"] for b in scored)
    assert all(r["coverage"]==1. and r["coverage_ci"]["status"]==ft.CI for r in ft.interval_summary(scored))


def test_no_test_calibration_and_immature_errors():
    cal=calibration();cal["H28:STEM:daily:1"].append(dict(origin=955,error=1.,max_label_index=983))
    with pytest.raises(ValueError):ft.construct_bands({c:np.ones(28) for c in fe.MEMBERS},28,955,cal)
    bands=ft.construct_bands({c:np.ones(28) for c in fe.MEMBERS},28,900,calibration())
    assert all(b["calibration_max_label"]<=900 and b["K"]==16 for b in bands)


def test_fixture_predict_deterministic_future_poison_and_category_isolation():
    f=sp.Fold(28,"test",955,"STEM");data=toy(984)
    one,r1=ft.predict(data,f)
    poison=data.astype({fe.TARGET:"object"})
    poison.loc[poison.time_index.gt(955),fe.TARGET]="POISON_FUTURE"
    two,r2=ft.predict(poison,f)
    assert ft.rows_to_json(one)==ft.rows_to_json(two)
    assert len(one)==112 and all(r["history_max_index"]==955 for r in r1)
    state=next(r for r in r1 if r["model"]==ml.MODEL)["training"]
    assert state["training_rows"]==928 and state["preprocessor"]["fit_cutoff"]==str(sp.index_day(955).date())
    assert all(np.isfinite(r["prediction"]) and r["prediction"]>=0 for r in one)
    mixed=pd.concat([data,toy(984,"Social Sciences")])
    with pytest.raises(ValueError):ft.predict(mixed,f)


def test_fit_failure_no_fallback_acceptance(monkeypatch):
    monkeypatch.setattr(ets,"fit_history",lambda *a,**k:dict(classical_success=False,error="fixture failure"))
    with pytest.raises(ValueError,match="Fit failed"):ft.predict(toy(984),sp.Fold(28,"test",955,"STEM"))


def test_frozen_recipe_context_and_parameters_readonly(research_root):
    recipe=it.load_recipe(research_root,research_root/it.RECIPE)
    assert recipe["selection"]["model"]==ml.MODEL
    assert recipe["protocols"]["28"]["model_recipe"]==ml.recipe()
    assert json.loads((ROOT/"reports/classical-models.json").read_text())["recipe"]==ets.recipe()


def test_protected_tamper_fails(tmp_path):
    p=tmp_path/"x";p.write_text("old")
    pins={"x":fe.sha256(p)};p.write_text("changed")
    with pytest.raises(it.IntervalError):it.verify_pins(tmp_path,pins)


def test_complete_fixture_execution_and_readonly_verification(tmp_path):
    root=tmp_path/"fixture-project";root.mkdir()
    data=pd.concat([toy(),toy(cat="Social Sciences")],ignore_index=True)
    path=root/fe.OUTPUT;path.parent.mkdir(parents=True);data.to_parquet(path,index=False)
    cal=root/"reports/task207-closure/intervals-chronological.json";cal.parent.mkdir(parents=True)
    cal.write_text(json.dumps(dict(calibration_residuals=calibration())))
    v=cal.parent/"verification.json";v.write_text("fixture")
    c=checked();c["protected_before_sha256"]={str(p.relative_to(root)):fe.sha256(p) for p in (cal,v)}
    out=root/"reports/task208-run"
    result=ft.execute(root,c,out)
    assert result["forecast_values"]==896 and result["intervals"]==384 and result["failed_fits"]==0
    assert ft.verify_saved(root,out)["status"]=="PASS"
    with pytest.raises(ValueError):ft.execute(root,c,out)
