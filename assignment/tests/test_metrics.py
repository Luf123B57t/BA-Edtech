"""TASK-206 light unit/fixture tests only: no real-data evaluation or training."""
from pathlib import Path
import ast
import copy
import json
import math

import numpy as np
import pandas as pd
from pandas.testing import assert_frame_equal
import pyarrow as pa
import pytest

from src.evaluation import metrics as ev
from src.evaluation import splits as sp
from src.models import baselines as bs
from src.features import build as fe
from scripts import run_task206_evaluation as runner

ROOT=Path(__file__).resolve().parents[1]


@pytest.fixture
def pairs():
    keys=ev.expected_keys()
    keys=keys.loc[keys.protocol.eq("H28") & keys.origin.eq(365) & keys.horizon_day.le(3)].reset_index(drop=True)
    labels=keys.copy();labels["actual"]=[0,2,4,1,3,5]
    forecasts=[]
    for model,offset in zip(ev.MODELS,[2,1,-1,0]):
        frame=keys.copy();frame["model"]=model;frame["prediction"]=np.maximum(labels.actual.to_numpy()+offset,0)
        forecasts.append(frame)
    return pd.concat(forecasts,ignore_index=True),labels,keys


def test_hand_mae_rmse_mape_and_denominators():
    result=ev.metric_values([0,2,4],[1,1,6])
    assert result["mae"]==pytest.approx(4/3) and result["rmse"]==pytest.approx(math.sqrt(2))
    assert result["mape"]==50 and result["n_pairs"]==3 and result["n_positive"]==2 and result["n_zero"]==1
    assert result["coverage"]==pytest.approx(2/3) and result["sum_squared_error"]==6
    assert result["units"]==ev.UNITS and result["mape_units"]=="percent"


@pytest.mark.parametrize("prediction",[[0,0],[1,2]])
def test_all_zero_is_undefined_not_zero(prediction):
    r=ev.metric_values([0,0],prediction)
    assert r["mape"] is None and r["mape_status"]=="UNDEFINED" and r["mape_reason"]=="ALL_ZERO_ACTUAL"
    assert r["coverage"]==0 and r["n_zero"]==2
    json.dumps(r,allow_nan=False)


@pytest.mark.parametrize("zero_count,status",[(9,"LOW_COVERAGE"),(4,"VALID")])
def test_low_coverage_threshold(zero_count,status):
    r=ev.metric_values([0]*zero_count+[10],[1]*zero_count+[12])
    assert r["mape"]==20 and r["mape_status"]==status and r["n_positive"]==1


@pytest.mark.parametrize("actual,prediction",[([],[]),([1],[1,2]),([1],[np.inf]),([np.nan],[1]),
    ([-1],[0]),([1],[-1]),([True],[1]),([1],[False]),(["1"],[1]),([1],["2"]),([.5],[1]),([[1]],[[1]])])
def test_bad_metric_inputs_fail(actual,prediction):
    with pytest.raises(ev.EvaluationError):ev.metric_values(actual,prediction)


def test_macro_rmse_from_mse_not_average_rmse():
    frame=pd.DataFrame({"category":["STEM","Social Sciences","Social Sciences","Social Sciences"],
                        "actual":[1,1,1,1],"prediction":[1,5,5,5]})
    micro=ev.aggregate_metric(frame);macro=ev.aggregate_metric(frame,macro=True)
    assert micro["mae"]==3 and macro["mae"]==2
    assert micro["rmse"]==pytest.approx(math.sqrt(12)) and macro["rmse"]==pytest.approx(math.sqrt(8))
    assert macro["rmse"]!=2 and macro["mape"]==200 and micro["mape"]==300
    assert macro["n_pairs"]==4 and macro["category_count"]==2


def test_macro_mape_undefined_category_not_silently_dropped():
    frame=pd.DataFrame({"category":["STEM","Social Sciences"],"actual":[0,2],"prediction":[1,3]})
    r=ev.aggregate_metric(frame,macro=True)
    assert r["mape"] is None and r["mape_reason"]=="UNDEFINED_CATEGORY_MAPE" and r["coverage"]==.5


@pytest.mark.parametrize("defect",["empty","duplicate","one_missing","all_missing","missing_model","extra",
    "bad_date","date_string","origin_float","wrong_origin","wrong_category","wrong_protocol","wrong_scenario","inf"])
def test_common_forecast_contract_fail_closed(pairs,defect):
    forecasts,labels,keys=pairs
    changed=forecasts.copy()
    if defect=="empty":changed=changed.iloc[:0]
    elif defect=="duplicate":changed=pd.concat([changed,changed.iloc[[0]]])
    elif defect=="one_missing":changed=changed.drop(changed.index[0])
    elif defect=="all_missing":changed=changed.loc[changed.horizon_day.ne(1)]
    elif defect=="missing_model":changed=changed.loc[changed.model.ne(ev.ML)]
    elif defect=="extra":
        extra=changed.iloc[[0]].copy();extra["horizon_day"]=4;extra["target_date"]=sp.index_day(369)
        changed=pd.concat([changed,extra])
    elif defect=="bad_date":changed.loc[0,"target_date"]+=pd.Timedelta(days=1)
    elif defect=="date_string":changed["target_date"]=changed.target_date.astype(str)
    elif defect=="origin_float":changed["origin"]=changed.origin.astype(float)
    elif defect=="wrong_origin":changed.loc[0,"origin"]=366
    elif defect=="wrong_category":changed.loc[0,"category"]="SIM_CAT"
    elif defect=="wrong_protocol":changed.loc[0,"protocol"]="H14"
    elif defect=="wrong_scenario":changed.loc[0,"scenario_id"]="SIM_43_VARIANT"
    else:changed["prediction"]=changed.prediction.astype(float);changed.loc[0,"prediction"]=np.inf
    with pytest.raises(ev.EvaluationError):ev.align_common(changed,labels,keys)


@pytest.mark.parametrize("defect",["duplicate","missing","category_contamination","negative","nan"])
def test_label_support_and_category_isolation(pairs,defect):
    forecasts,labels,keys=pairs;labels=labels.copy()
    if defect=="duplicate":labels=pd.concat([labels,labels.iloc[[0]]])
    elif defect=="missing":labels=labels.iloc[:-1]
    elif defect=="category_contamination":labels.loc[0,"category"]="Social Sciences"
    elif defect=="negative":labels.loc[0,"actual"]=-1
    else:labels["actual"]=labels.actual.astype(float);labels.loc[0,"actual"]=np.nan
    with pytest.raises(ev.EvaluationError):ev.align_common(forecasts,labels,keys)


def test_shuffle_invariance_and_paired_per_origin(pairs):
    forecasts,labels,keys=pairs
    common=ev.align_common(forecasts,labels,keys)
    shuffled=ev.align_common(forecasts.sample(frac=1,random_state=1),labels.sample(frac=1,random_state=2),keys)
    assert_frame_equal(common,shuffled)
    assert ev.score_common(common)==ev.score_common(shuffled)
    paired=ev.paired_losses(common)
    assert paired==ev.paired_losses(shuffled)
    ml=[r for r in paired if r["model"]==ev.ML and r["scope"]=="category_origin"]
    assert len(ml)==2 and all(r["delta_mae"]==-1 and r["wins"]==3 and r["n_origin_blocks"]==1 for r in ml)
    reference=[r for r in paired if r["model"]==ev.REFERENCE]
    assert all(r["delta_mae"]==0 and r["ties"]==r["n_pairs"] for r in reference)
    assert all(r["wins"]+r["ties"]+r["losses"]==r["n_pairs"] and r["power"]=="NOT_ESTIMATED" for r in paired)
    assert all(r["origin_wins"]+r["origin_ties"]+r["origin_losses"]==r["n_origin_blocks"] for r in paired)


def test_protocol_geometry_separate_and_no_independence_claim():
    keys=ev.expected_keys()
    assert len(keys)==504 and keys.groupby("protocol").size().to_dict()=={"H28":168,"H56":336}
    assert len(ev.tuning_folds())==12 and sum(1 for f in ev.tuning_folds() if f.horizon==28)==6
    assert not keys.duplicated(ev.KEYS).any()


@pytest.mark.parametrize("fold",[sp.Fold(28,"calibration",449,"STEM"),sp.Fold(28,"diagnostic",871,"STEM"),
    sp.Fold(28,"test",955,"STEM"),sp.Fold(28,"test",983,"Social Sciences"),sp.Fold(56,"test",955,"STEM")])
def test_nontuning_access_rejected_before_io(fold,monkeypatch):
    def forbidden(*args,**kwargs):raise AssertionError("Forbidden target I/O")
    monkeypatch.setattr(ev.pq,"read_table",forbidden)
    with pytest.raises(ev.EvaluationError,match="TUNING_ONLY"):ev.read_tuning_labels(object(),fold,sp.AccessLedger(fold.horizon))
    with pytest.raises(ev.EvaluationError,match="TUNING_ONLY"):ev.read_prefix(object(),fold)


@pytest.mark.parametrize("horizon,origin,cutoff",[(28,421,449),(56,477,533)])
def test_label_io_exact_mature_window_and_ledger(horizon,origin,cutoff,tmp_path,monkeypatch):
    fold=sp.Fold(horizon,"tuning",origin,"STEM");ledger=sp.AccessLedger(horizon);reads=[]
    def fake_read(path,**kwargs):
        assert len(ledger.events)==1 and ledger.events[0]["knowledge_cutoff"]==cutoff
        reads.append(kwargs);indices=list(range(origin+1,origin+horizon+1))
        return pa.Table.from_pandas(pd.DataFrame({"scenario_id":"SIM_42_MAIN","published_domain":"STEM",
            "date":[sp.index_day(t) for t in indices],"time_index":indices,fe.TARGET:[2]*horizon}))
    monkeypatch.setattr(ev.pq,"read_table",fake_read)
    labels=ev.read_tuning_labels(tmp_path,fold,ledger)
    assert len(labels)==horizon and labels.target_date.max()==sp.index_day(cutoff)
    assert reads[0]["filters"]==[("scenario_id","=","SIM_42_MAIN"),("published_domain","=","STEM"),
        ("time_index",">=",origin+1),("time_index","<=",origin+horizon)]
    assert ledger.phase=="tuning" and len(ledger.events)==1


def test_wrong_protocol_ledger_and_phase_no_io(tmp_path,monkeypatch):
    monkeypatch.setattr(ev.pq,"read_table",lambda *a,**k:pytest.fail("No label I/O allowed"))
    with pytest.raises(sp.SplitError):ev.read_tuning_labels(tmp_path,sp.Fold(28,"tuning",365,"STEM"),sp.AccessLedger(56))
    ledger=sp.AccessLedger(28);ledger.phase="diagnostic"
    with pytest.raises(sp.SplitError):ev.read_tuning_labels(tmp_path,sp.Fold(28,"tuning",365,"STEM"),ledger)


def test_baseline_future_poison_and_other_category_cannot_change_predictions():
    fold=sp.Fold(28,"tuning",365,"STEM");index=np.arange(394,dtype=np.int64)
    data=pd.DataFrame({"scenario_id":"SIM_42_MAIN","published_domain":"STEM","time_index":index,
        "date":pd.date_range(sp.ANCHOR,periods=len(index)),fe.TARGET:index%9})
    recorded={(fold.fold_id,model):ev.digest(bs.serialize_forecast(bs.forecast_fold(data,fold,model))) for model in bs.MODELS}
    first,_=ev.baseline_predictions(data,fold,recorded)
    data[fe.TARGET]=data[fe.TARGET].astype(object);data.loc[data.time_index.gt(365),fe.TARGET]="FUTURE_POISON"
    other=data.copy();other["published_domain"]="Social Sciences";other[fe.TARGET]="OTHER_CATEGORY_POISON"
    second,_=ev.baseline_predictions(pd.concat([data,other]),fold,recorded)
    assert first==second
    with pytest.raises(ev.EvaluationError,match="HASH_MISMATCH"):
        ev.baseline_predictions(data,fold,{k:"0"*64 for k in recorded})


def test_baseline_report_transport_path_inventory():
    text="\n".join(f"| {f.fold_id} | {model} | x | x | True | FORECAST_ONLY | {'a'*64} |" for f in ev.tuning_folds() for model in bs.MODELS)
    assert len(ev.baseline_hashes(text))==24
    with pytest.raises(ev.EvaluationError):ev.baseline_hashes(text.splitlines()[0])
    with pytest.raises(ev.EvaluationError):ev.baseline_hashes(text+'\n'+text.splitlines()[0])


def fake_document(model):
    recipe={"smoothing_level":.2,"optimized":False} if model==ev.ETS else {"params":{"random_state":42,"early_stopping":False,"max_iter":80}}
    rows=[]
    for f in sp.folds():
        points=[]
        if f.stage=="tuning":
            points=[{"scenario_id":f.scenario_id,"published_domain":f.category,"origin":f.origin,
                "horizon":f.horizon,"horizon_day":h,"model":model,"date":sp.index_day(f.origin+h).isoformat(),
                "origin_date":sp.index_day(f.origin).isoformat(),"as_of_utc":fe.end_of_day(sp.index_day(f.origin)).isoformat(),
                "prediction":3.0} for h in range(1,f.horizon+1)]
        rows.append({"fold_id":f.fold_id,"stage":f.stage,"params":None,"runtime_seconds":None if f.stage=="test" else .1,
            "forecast":{"rows":points} if f.stage=="tuning" else None,
            "fit_status":"FINAL_TEST_LOCKED" if f.stage=="test" else "CLASSICAL_FIT_SUCCESS" if model==ev.ETS else "ML_FIT_SUCCESS"})
    return {"recipe":recipe,"rows":rows,"final_test":"LOCKED","outcome_reads":0}


@pytest.mark.parametrize("model",[ev.ETS,ev.ML])
def test_frozen_forecasts_no_calibration_or_test_rows(model):
    document=fake_document(model);rows,runtime=ev.frozen_predictions(document,model)
    assert len(rows)==504 and len(runtime)==12 and all(r["model"]==model for r in rows)
    for row in document["rows"]:
        if row["stage"]=="test":row["params"]={"illegal":1};break
    with pytest.raises(ev.EvaluationError,match="LOCKED"):ev.frozen_predictions(document,model)


def test_frozen_recipe_and_checksum_fail_closed(tmp_path):
    document=fake_document(ev.ML);document["recipe"]["params"]["early_stopping"]=True
    with pytest.raises(ev.EvaluationError,match="recipe"):ev.frozen_predictions(document,ev.ML)
    path=tmp_path/"model.json";path.write_text('{}')
    with pytest.raises(ev.EvaluationError,match="CHECKSUM"):ev.read_json(path,"0"*64)


@pytest.mark.parametrize("precision,valid",[("ns",True),("serialized_us",True),("prior_us",False),("next_day",False)])
def test_frozen_asof_display_precision(precision,valid):
    points=fake_document(ev.ETS)["rows"][0]["forecast"]["rows"]
    origin=sp.index_day(365);cutoff=fe.end_of_day(origin)
    value={"ns":cutoff,"serialized_us":cutoff.floor("us"),"prior_us":cutoff.floor("us")-pd.Timedelta(microseconds=1),
           "next_day":cutoff+pd.Timedelta(nanoseconds=1)}[precision]
    for point in points:point["as_of_utc"]=value.isoformat()
    if valid:assert len(ev.forecast_records(points,sp.Fold(28,"tuning",365,"STEM"),ev.ETS))==28
    else:
        with pytest.raises(ev.EvaluationError,match="timestamp"):ev.forecast_records(points,sp.Fold(28,"tuning",365,"STEM"),ev.ETS)


def test_no_model_fit_or_training_import_in_evaluator():
    for relative in ["src/evaluation/metrics.py","scripts/run_task206_evaluation.py"]:
        tree=ast.parse((ROOT/relative).read_text())
        assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="fit" for n in ast.walk(tree))
        assert not any(isinstance(n,ast.ImportFrom) and n.module in ("src.models.ml","src.models.classical","sklearn.ensemble","statsmodels.tsa.holtwinters") for n in ast.walk(tree))


def test_semantic_serialization_keeps_predictions_drops_only_volatile(pairs):
    forecasts,labels,keys=pairs;common=ev.align_common(forecasts,labels,keys)
    one={"metrics":ev.score_common(common),"paired":ev.paired_losses(common),"runtime_seconds":.1,"started_utc":"one"}
    two=copy.deepcopy(one);two.update(runtime_seconds=2,started_utc="two")
    assert ev.digest(ev.semantic_view(one))==ev.digest(ev.semantic_view(two))
    json.dumps(one,sort_keys=True,allow_nan=False)
    two["metrics"][0]["mae"]+=1
    assert ev.digest(ev.semantic_view(one))!=ev.digest(ev.semantic_view(two))


def test_dry_run_fixture_no_write_no_score(tmp_path,monkeypatch):
    checked={"status":"DRY_RUN_PASS_NO_SCORING","protected_pins":{},"source_hashes":{},"target_column_reads":0}
    monkeypatch.setattr(ev,"preflight",lambda root:checked)
    monkeypatch.setattr(ev,"evaluate",lambda *a,**k:pytest.fail("Dry-run must not score"))
    result=runner.dry_run(tmp_path,tmp_path/"new",ev)
    assert result["target_column_reads"]==0 and list(tmp_path.iterdir())==[]


def test_real_preflight_logic_uses_schema_without_actual_column_reads(tmp_path,monkeypatch,pairs):
    forecasts,_,keys=pairs
    (tmp_path/"specs").mkdir();(tmp_path/"specs/plan.md").write_text("fixture-plan")
    (tmp_path/"reports").mkdir()
    text="\n".join(f"| {f.fold_id} | {model} | x | x | True | FORECAST_ONLY | {'a'*64} |" for f in ev.tuning_folds() for model in bs.MODELS)
    (tmp_path/"reports/baselines.md").write_text(text)
    monkeypatch.setattr(ev,"protected_pins",lambda root:{})
    monkeypatch.setattr(ev,"hashes",lambda root,pins:{})
    monkeypatch.setattr(ev.sp,"validate_plan",lambda text:None)
    monkeypatch.setattr(ev,"expected_keys",lambda:keys)
    known=forecasts.loc[forecasts.model.isin([ev.ETS,ev.ML])].to_dict(orient="records")
    monkeypatch.setattr(ev,"load_frozen",lambda root,pins:(known,[]))
    monkeypatch.setattr(ev.pq,"read_schema",lambda path:pa.schema([(fe.TARGET,pa.int64()),*[(f"fixture{i}",pa.int64()) for i in range(13)]]))
    monkeypatch.setattr(ev.pq,"read_table",lambda *a,**k:pytest.fail("Dry-run must not read targets"))
    checked=ev.preflight(tmp_path)
    assert checked["target_column_reads"]==0 and checked["planned_target_keys_per_model"]==6


def test_runner_failure_has_nonzero_summary_no_fake_metrics(tmp_path,monkeypatch):
    monkeypatch.setattr(ev,"preflight",lambda root:{})
    def failed(*args,**kwargs):raise ev.EvaluationError("Injected fixture failure, no evaluation")
    monkeypatch.setattr(ev,"evaluate",failed)
    folder=tmp_path/"new"
    summary,code=runner.run(tmp_path,folder,ev)
    assert code==1 and summary["status"]=="RUN_FAILED" and summary["error"]["message"].startswith("Injected")
    assert (folder/"summary.json").exists() and not (folder/"model-comparison.json").exists()


def test_csv_json_and_no_overwrite(tmp_path,pairs):
    common=ev.align_common(*pairs[:2],expected=pairs[2]);rows=ev.score_common(common)
    runner.write_json(tmp_path/"metrics.json",rows);runner.write_csv(tmp_path/"metrics.csv",rows)
    assert json.loads((tmp_path/"metrics.json").read_text())==rows
    assert len(pd.read_csv(tmp_path/"metrics.csv"))==len(rows)
    with pytest.raises(FileExistsError):runner.write_json(tmp_path/"metrics.json",rows)
    with pytest.raises(ValueError,match="OUTPUT_EXISTS"):runner.no_overwrite(tmp_path)
