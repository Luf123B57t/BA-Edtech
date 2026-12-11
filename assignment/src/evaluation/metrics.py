"""TASK-206: tuning-only, category-level metrics; never fits a model.

Full evaluation is user-operated. Source forecasts are immutable; only the two
fixed baselines are recomputed from origin-bounded prefixes. No test unlock.
"""
from __future__ import annotations

import importlib.metadata
import json
import math
from pathlib import Path
import re
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from src.features import build as fe
from src.evaluation import splits as sp
from src.models import baselines as bs

VERSION = "TASK206-tuning-category-metrics-v1"
ETS = "ETS_ANN_SES_FIXED_ALPHA_0.2"
ML = "HistGradientBoostingRegressor_fixed_seed42"
MODELS = ("naive", "seasonal_naive_7", ETS, ML)
REFERENCE = "seasonal_naive_7"
UNITS = "registrations/category/day"
KEYS = ["scenario_id", "protocol", "category", "origin", "horizon_day", "target_date"]
SOURCES = ("src/evaluation/metrics.py", "tests/test_metrics.py", "scripts/run_task206_evaluation.py")
ML_SHA = "dff301ee821274f2839cb8d4c49ff868210dee8a68d8303c3cfebd21ae4d2189"
REVIEW_PINS = {
    "reports/ml-models.json": "dff301ee821274f2839cb8d4c49ff868210dee8a68d8303c3cfebd21ae4d2189",
    "reports/ml.md": "317e210a229e30c453c0f7263c7634cd22408e4b25d0abfffc9456a24bfc95c1",
    "reports/task205-checks/dry-run.log": "f61e2d49f4a1f25da4e2b296dc177d2b001e18262eb48347c611f48f4362fa31",
    "reports/task205-checks/pytest-exit-code.txt": "9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa",
    "reports/task205-checks/pytest-source-hashes.json": "fe40e5b6d0793929cee63977c34d1b0a4d6f3ed256a300ca077495d0d28931ea",
    "reports/task205-checks/pytest-temp-dir.txt": "af556ce1109d6748bd7581c71c6e86680ecbd2c01375ffcea9ae2c542fe02bea",
    "reports/task205-checks/pytest.log": "a750ed618a83afe80a39c096fba909cc7e77803d3fb5a7c335c5b383482fbcb8",
    "reports/task205-checks/pytest.xml": "a043c9e27fda6fe3312dbe601cbe8ae181f4a370949a79e72249849cfe6368c5",
    "reports/task205-checks/training-console.log": "74045503babe03e1dba08dddcc92b28f6c96686e6bf1b66414eb49a2757eceac",
    "reports/task205-run/summary.json": "e178da21dc62099434a83d052f5e0cf8ad7960e1362ed40ce822e7e99a457551",
    "reports/task205-run/train.log": "98a8a12da98ff65184825b5f79c280ed9a572a8342eba97fc33409bf2168e598",
    "scripts/run_task205_ml.py": "7398075ad6792414bf447936367d00d5cf0a4c2a8126ef4e98dc8f2389b35017",
    "specs/decisions.md": "6e6d56585ad02ccbc52c03a2fed2d48b4892858ac8da348d134b17341ed311a3",
    "src/models/ml.py": "dfed310956bb7fd53527b9e6d53e72c97fc49e99b61d128e4bee8beb93db3363",
    "tests/test_ml.py": "5f22524b150c4ecbf42720e99dc6c6f8f6c860421a11aafa2c50b1fc61d1303a"
}


class EvaluationError(ValueError):
    """Fail closed on invalid inputs, support, provenance or access."""


def require(condition, message):
    if not condition:
        raise EvaluationError(message)


def digest(value):
    return bs.fingerprint(value)


def semantic_view(value):
    volatile = {"runtime_seconds", "started_utc", "finished_utc"}
    if isinstance(value, dict):
        return {k: semantic_view(v) for k, v in value.items() if k not in volatile}
    if isinstance(value, list):
        return [semantic_view(v) for v in value]
    return value


def _numbers(value, *, counts=False):
    array = np.asarray(value)
    require(array.ndim == 1 and len(array) > 0 and array.dtype.kind in "iuf", "Empty/nonnumeric/bool metric input")
    array = array.astype(float)
    require(np.isfinite(array).all() and (array >= 0).all(), "Missing/nonfinite/negative metric input")
    if counts:
        require((array == np.floor(array)).all(), "Actuals must be integer counts")
    return array


def metric_values(actual, prediction):
    y, p = _numbers(actual, counts=True), _numbers(prediction)
    require(y.shape == p.shape, "Unequal metric support")
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            ae = np.abs(y-p)
            squared = (y-p)**2
            positive = y > 0
            percentage = ae[positive]/y[positive]
            mae, mse = float(np.mean(ae)), float(np.mean(squared))
            mape = float(100*np.mean(percentage)) if positive.any() else None
    except FloatingPointError as error:
        raise EvaluationError("Metric overflow") from error
    n, npos = len(y), int(positive.sum())
    return {"mae": mae, "rmse": math.sqrt(mse), "mape": mape, "n_pairs": n,
            "n_positive": npos, "n_zero": n-npos, "coverage": npos/n,
            "mape_status": "UNDEFINED" if not npos else "LOW_COVERAGE" if npos/n < .2 else "VALID",
            "mape_reason": "ALL_ZERO_ACTUAL" if not npos else None,
            "sum_absolute_error": float(np.sum(ae)), "sum_squared_error": float(np.sum(squared)),
            "sum_absolute_percentage_error": float(np.sum(percentage)), "units": UNITS, "mape_units": "percent"}


def tuning_guard(fold):
    fold.validate()
    require(fold.stage == "tuning", "TUNING_ONLY: calibration/diagnostic/test access forbidden")
    return sp.PROTOCOLS[fold.horizon].freeze


def tuning_folds():
    return [f for f in sp.folds() if f.stage == "tuning"]


def expected_keys():
    return pd.DataFrame([{
        "scenario_id": f.scenario_id, "protocol": f"H{f.horizon}", "category": f.category,
        "origin": f.origin, "horizon_day": h, "target_date": sp.index_day(f.origin+h)}
        for f in tuning_folds() for h in range(1, f.horizon+1)])


def _validate_keys(frame):
    require(set(KEYS).issubset(frame) and not frame.empty, "Missing/empty forecast keys")
    require(not frame[KEYS].isna().any().any(), "Null forecast key")
    require(frame.scenario_id.eq("SIM_42_MAIN").all(), "Wrong scenario")
    require(frame.category.isin(fe.MEMBERS).all(), "Wrong category; no SIM_CAT/course keys")
    require(frame.protocol.isin(["H28", "H56"]).all(), "Wrong protocol")
    require(frame.origin.dtype.kind in "iu" and frame.horizon_day.dtype.kind in "iu", "Integer key dtype required")
    require(pd.api.types.is_datetime64_ns_dtype(frame.target_date.dtype)
            and frame.target_date.dt.tz is None, "Naive ns target dates required")
    for horizon, plan in sp.PROTOCOLS.items():
        group = frame.loc[frame.protocol.eq(f"H{horizon}")]
        require(group.origin.isin(plan.tuning).all() and group.horizon_day.between(1,horizon).all(),
                "Wrong origin/horizon-day for tuning protocol")
    require(frame.target_date.eq(sp.ANCHOR+pd.to_timedelta(frame.origin+frame.horizon_day, unit="D")).all(),
            "Wrong target date/origin alignment")


def _support(frame):
    return set(frame[KEYS].itertuples(index=False, name=None))


def validate_forecasts(forecasts, expected=None):
    _validate_keys(forecasts)
    require({"model", "prediction"}.issubset(forecasts), "Missing model/prediction")
    require(set(forecasts.model) == set(MODELS), "All four canonical models required")
    require(not forecasts.duplicated([*KEYS, "model"]).any(), "Duplicate forecast keys")
    _numbers(forecasts.prediction)
    support = _support(expected) if expected is not None else _support(forecasts.loc[forecasts.model.eq(REFERENCE)])
    for model in MODELS:
        actual = _support(forecasts.loc[forecasts.model.eq(model)])
        require(actual == support,
                f"UNEQUAL_SUPPORT model={model} missing={len(support-actual)} extra={len(actual-support)}")
    return forecasts.sort_values([*KEYS, "model"]).reset_index(drop=True)


def align_common(forecasts, labels, expected=None):
    forecasts = validate_forecasts(forecasts, expected)
    _validate_keys(labels)
    require("actual" in labels and not labels.duplicated(KEYS).any(), "Missing/duplicate actual keys")
    _numbers(labels.actual, counts=True)
    support = _support(forecasts)
    require(_support(labels) == support, "UNEQUAL_LABEL_SUPPORT; no inner join or zero imputation")
    result = forecasts.merge(labels[[*KEYS,"actual"]], on=KEYS, how="left", validate="many_to_one")
    require(len(result) == len(forecasts) and result.actual.notna().all(), "Common-key join lost rows")
    return result.sort_values([*KEYS,"model"]).reset_index(drop=True)


def aggregate_metric(group, *, macro=False):
    result = metric_values(group.actual.to_numpy(), group.prediction.to_numpy())
    result.update(category_count=int(group.category.nunique()),
                  weighting="EQUAL_CATEGORY_MEAN_LOSS" if macro else "EQUAL_FORECAST_KEYS")
    if macro:
        categories = [metric_values(g.actual.to_numpy(),g.prediction.to_numpy()) for _,g in group.groupby("category",sort=True)]
        result["mae"] = float(np.mean([m["mae"] for m in categories]))
        result["rmse"] = math.sqrt(float(np.mean([m["sum_squared_error"]/m["n_pairs"] for m in categories])))
        result["macro_category_coverage"] = float(np.mean([m["coverage"] for m in categories]))
        if any(m["mape"] is None for m in categories):
            result.update(mape=None,mape_status="UNDEFINED",mape_reason="UNDEFINED_CATEGORY_MAPE")
        else:
            result["mape"] = float(np.mean([m["mape"] for m in categories]))
            result["mape_status"] = "LOW_COVERAGE" if any(m["coverage"] < .2 for m in categories) else "VALID"
        result["denominator_policy"] = "MAE/MSE equal category weight;MAPE equal category positive-support means;coverage/sums pooled"
    else:
        result["denominator_policy"] = "MAE/MSE all keys;MAPE positive actual keys only"
    return result


def _groups(frame, columns):
    for key, group in frame.groupby(columns,sort=True,dropna=False):
        values=key if isinstance(key,tuple) else (key,)
        yield dict(zip(columns,[v.item() if isinstance(v,np.generic) else v for v in values])),group


def score_common(common):
    rows = []
    for scope,columns,macro in [
        ("category",["protocol","category","model"],False),
        ("category_origin",["protocol","category","model","origin"],False),
        ("category_horizon_day",["protocol","category","model","horizon_day"],False),
        ("protocol_micro",["protocol","model"],False),("protocol_macro_category",["protocol","model"],True),
        ("origin_micro",["protocol","model","origin"],False),("origin_macro_category",["protocol","model","origin"],True),
        ("horizon_day_micro",["protocol","model","horizon_day"],False),
        ("horizon_day_macro_category",["protocol","model","horizon_day"],True)]:
        for info,group in _groups(common,columns):
            rows.append({"scope":scope,**info,**aggregate_metric(group,macro=macro)})
    return rows


def paired_losses(common):
    reference=common.loc[common.model.eq(REFERENCE),[*KEYS,"actual","prediction"]].copy()
    reference["reference_ae"]=np.abs(reference.actual-reference.prediction)
    paired=common.merge(reference[[*KEYS,"reference_ae"]],on=KEYS,how="left",validate="many_to_one")
    paired["model_ae"]=np.abs(paired.actual-paired.prediction)
    paired["difference"]=paired.model_ae-paired.reference_ae
    output=[]
    for scope,columns,macro in [("category_origin",["protocol","category","model","origin"],False),
        ("category",["protocol","category","model"],False),
        ("protocol_micro",["protocol","model"],False),("protocol_macro_category",["protocol","model"],True)]:
        for info,group in _groups(paired,columns):
            difference=group.difference.to_numpy();ties=np.isclose(difference,0,rtol=0,atol=1e-12)
            means=group.groupby("category")[["model_ae","reference_ae","difference"]].mean() if macro else group[["model_ae","reference_ae","difference"]].mean().to_frame().T
            origins=(group.groupby(["origin","category"]).difference.mean().groupby("origin").mean()
                     if macro else group.groupby("origin").difference.mean()).to_numpy()
            origin_ties=np.isclose(origins,0,rtol=0,atol=1e-12)
            output.append({"scope":scope,**info,"reference":REFERENCE,"n_pairs":len(group),
                "n_origin_blocks":int(group.origin.nunique()),"category_count":int(group.category.nunique()),
                "model_mae":float(means.model_ae.mean()),"reference_mae":float(means.reference_ae.mean()),
                "delta_mae":float(means.difference.mean()),"wins":int(((difference<0)&~ties).sum()),
                "ties":int(ties.sum()),"losses":int(((difference>0)&~ties).sum()),"tie_atol":1e-12,
                "origin_wins":int(((origins<0)&~origin_ties).sum()),"origin_ties":int(origin_ties.sum()),
                "origin_losses":int(((origins>0)&~origin_ties).sum()),
                "weighting":"EQUAL_CATEGORY" if macro else "EQUAL_FORECAST_KEYS",
                "power":"NOT_ESTIMATED","statistical_superiority":"NOT_ESTABLISHED","units":UNITS})
    return output


def read_json(path, expected_hash):
    require(fe.sha256(path)==expected_hash,f"CHECKSUM_MISMATCH {path.name}")
    return json.loads(path.read_text())


def protected_pins(root):
    model=read_json(root/"reports/ml-models.json",ML_SHA)
    pins=dict(model["protected_before_sha256"])
    require(len(pins)==66 and pins==model["protected_after_sha256"],"Protected baseline conflict")
    pins.update(REVIEW_PINS)
    return pins


def hashes(root,pins):
    return {p:fe.sha256(root/p) for p in pins}


def baseline_hashes(text):
    records={}
    for line in text.splitlines():
        if not line.startswith("| SIM_42_MAIN:"):continue
        parts=[p.strip() for p in line.split("|")[1:-1]]
        if len(parts)==7 and ":tuning:" in parts[0] and parts[1] in bs.MODELS:
            require(re.fullmatch(r"[0-9a-f]{64}",parts[-1]),"Missing baseline transport hash")
            key=(parts[0],parts[1]);require(key not in records,"Duplicate baseline report entry")
            records[key]=parts[-1]
    require(len(records)==24,"Expected24baseline tuning paths")
    return records


def forecast_records(points,fold,model):
    tuning_guard(fold)
    require(len(points)==fold.horizon,"Incomplete frozen forecast path")
    records=[]
    for h,p in enumerate(points,1):
        require(p["scenario_id"]==fold.scenario_id and p["published_domain"]==fold.category
                and p["origin"]==fold.origin and p["horizon"]==fold.horizon and p["horizon_day"]==h
                and p["model"]==model,"Frozen forecast identity mismatch")
        display=pd.Timestamp(p["as_of_utc"]);cutoff=fe.end_of_day(sp.index_day(fold.origin))
        # Pandas' timezone-aware ISO JSON displays .999999000 for an in-memory
        # .999999999 cutoff. Permit only this sub-microsecond display loss.
        require(pd.Timestamp(p["origin_date"])==sp.index_day(fold.origin) and display.tzinfo is not None
                and display.utcoffset()==pd.Timedelta(0) and display.floor("us")==cutoff.floor("us"),
                "Frozen timestamp mismatch")
        records.append({"scenario_id":fold.scenario_id,"protocol":f"H{fold.horizon}","category":fold.category,
                        "origin":fold.origin,"horizon_day":h,"target_date":pd.Timestamp(p["date"]),
                        "model":model,"prediction":p["prediction"]})
    _validate_keys(pd.DataFrame(records));_numbers([r["prediction"] for r in records])
    return records


def frozen_predictions(document,model):
    require(document["final_test"]=="LOCKED" and document["outcome_reads"]==0,"Frozen artifact access status conflict")
    require(len(document["rows"])==78,"Frozen fold count conflict")
    if model==ETS:
        require(document["recipe"]["smoothing_level"]==.2 and document["recipe"]["optimized"] is False,"Frozen ETS recipe changed")
    else:
        params=document["recipe"]["params"]
        require(params["random_state"]==42 and params["early_stopping"] is False and params["max_iter"]==80,"Frozen ML recipe changed")
    records=[];runtime=[]
    for row,fold in zip(document["rows"],sp.folds()):
        require(row["fold_id"]==fold.fold_id and row["stage"]==fold.stage,"Frozen fold/order conflict")
        if fold.stage=="test":
            require(row["fit_status"]=="FINAL_TEST_LOCKED" and row["forecast"] is None
                    and row["params"] is None and row["runtime_seconds"] is None,"FINAL_TEST_LOCKED violated")
        if fold.stage!="tuning":continue
        require(row["fit_status"]==("CLASSICAL_FIT_SUCCESS" if model==ETS else "ML_FIT_SUCCESS"),"Frozen fitting failure/fallback not eligible")
        records.extend(forecast_records(row["forecast"]["rows"],fold,model))
        runtime.append({"fold_id":fold.fold_id,"model":model,"runtime_seconds":row["runtime_seconds"],
                        "scope":"INHERITED_FIT_AND_FORECAST_RUNTIME"})
    return records,runtime


def load_frozen(root,pins):
    ets=read_json(root/"reports/classical-models.json",pins["reports/classical-models.json"])
    ml=read_json(root/"reports/ml-models.json",pins["reports/ml-models.json"])
    one,runtime1=frozen_predictions(ets,ETS);two,runtime2=frozen_predictions(ml,ML)
    return one+two,runtime1+runtime2


def read_prefix(root,fold):
    tuning_guard(fold)
    filters=[("scenario_id","=",fold.scenario_id),("published_domain","=",fold.category),("time_index","<=",fold.origin)]
    return pq.read_table(root/fe.OUTPUT,columns=[*fe.KEYS,"time_index",fe.TARGET],filters=filters).to_pandas()


def baseline_predictions(prefix,fold,recorded):
    tuning_guard(fold)
    records=[];runtime=[]
    for model in bs.MODELS:
        start=time.perf_counter();frame=bs.forecast_fold(prefix,fold,model)
        transport=bs.serialize_forecast(frame)
        require(digest(transport)==recorded[(fold.fold_id,model)],f"BASELINE_TRANSPORT_HASH_MISMATCH {fold.fold_id}/{model}")
        records.extend(forecast_records(transport["rows"],fold,model))
        runtime.append({"fold_id":fold.fold_id,"model":model,"runtime_seconds":time.perf_counter()-start,
                        "scope":"BASELINE_RECOMPUTE_ONLY_NOT_TRAINING_COMPARISON"})
    return records,runtime


def read_tuning_labels(root,fold,ledger):
    cutoff=tuning_guard(fold)
    # AccessLedger authorization is deliberately BEFORE target file I/O.
    ledger.authorize(fold,purpose="selection",knowledge_cutoff=cutoff)
    filters=[("scenario_id","=",fold.scenario_id),("published_domain","=",fold.category),
             ("time_index",">=",fold.origin+1),("time_index","<=",fold.origin+fold.horizon)]
    data=pq.read_table(root/fe.OUTPUT,columns=[*fe.KEYS,"time_index",fe.TARGET],filters=filters).to_pandas()
    data=data.sort_values("time_index").reset_index(drop=True)
    require(data.time_index.tolist()==list(range(fold.origin+1,fold.origin+fold.horizon+1)),"Missing/duplicate/misordered labels")
    labels=pd.DataFrame({"scenario_id":data.scenario_id,"protocol":f"H{fold.horizon}","category":data.published_domain,
        "origin":fold.origin,"horizon_day":data.time_index-fold.origin,"target_date":data.date,"actual":data[fe.TARGET]})
    _validate_keys(labels);_numbers(labels.actual,counts=True)
    require(labels.scenario_id.eq(fold.scenario_id).all() and labels.category.eq(fold.category).all(),"Cross-category/scenario label contamination")
    return labels


def preflight(root):
    root=Path(root).resolve();pins=protected_pins(root)
    require(hashes(root,pins)==pins,"Protected checksum mismatch")
    sp.validate_plan((root/"specs/plan.md").read_text())
    known,runtimes=load_frozen(root,pins)
    baseline_hashes((root/"reports/baselines.md").read_text())
    expected=expected_keys()
    for model in [ETS,ML]:
        frame=pd.DataFrame([p for p in known if p["model"]==model]);_validate_keys(frame)
        require(not frame.duplicated(KEYS).any() and _support(frame)==_support(expected),"Frozen model unequal support")
        _numbers(frame.prediction)
    schema=pq.read_schema(root/fe.OUTPUT)
    require(len(schema)==14 and str(schema.field(fe.TARGET).type)=="int64","Category schema changed")
    return {"status":"DRY_RUN_PASS_NO_SCORING","protected_pins":pins,"source_hashes":hashes(root,SOURCES),
        "runtime_versions":{p:importlib.metadata.version(p) for p in ("numpy","pandas","pyarrow")},
        "planned_target_keys_per_model":len(expected),"planned_forecast_values":len(expected)*len(MODELS),
        "tuning_fold_category_origins":len(tuning_folds()),"final_test":"LOCKED","target_column_reads":0,
        "cutoffs":{"H28":449,"H56":533},"no_model_fitting":True}


def evaluate(root,checked):
    """USER --run only. No fitted-model APIs or calibration/diagnostic labels."""
    root=Path(root);start=time.perf_counter();pins=checked["protected_pins"]
    frozen,runtimes=load_frozen(root,pins)
    recorded=baseline_hashes((root/"reports/baselines.md").read_text())
    ledgers={h:sp.AccessLedger(h) for h in sp.PROTOCOLS};labels=[];allforecasts=list(frozen)
    for fold in tuning_folds():
        baseline,elapsed=baseline_predictions(read_prefix(root,fold),fold,recorded)
        allforecasts.extend(baseline);runtimes.extend(elapsed)
        labels.append(read_tuning_labels(root,fold,ledgers[fold.horizon]))
    common=align_common(pd.DataFrame(allforecasts),pd.concat(labels,ignore_index=True),expected_keys())
    metrics=score_common(common);paired=paired_losses(common)
    ranks=[]
    for protocol in ("H28","H56"):
        scores=sorted([r for r in metrics if r["scope"]=="protocol_micro" and r["protocol"]==protocol],key=lambda r:(r["mae"],r["model"]))
        distinct=sorted(set(r["mae"] for r in scores))
        ranks.extend({"protocol":protocol,"model":r["model"],"rank":distinct.index(r["mae"])+1,"mae":r["mae"],
            "role":"DESCRIPTIVE_TUNING_ONLY_NO_PROMOTION"} for r in scores)
    after=hashes(root,pins);sources_after=hashes(root,checked["source_hashes"])
    require(after==pins and sources_after==checked["source_hashes"],"Integrity changed during evaluation")
    keyrecords=json.loads(expected_keys().to_json(orient="records",date_format="iso",date_unit="ns"))
    coverage=[{k:r[k] for k in r if k not in ("mae","rmse","mape","sum_absolute_error","sum_squared_error","sum_absolute_percentage_error")}
              | {"mape":r["mape"]} for r in metrics]
    result={"version":VERSION,"status":"EVALUATED_PENDING_REVIEW","E-209..E-212":"NOT_VERIFIED_PENDING_REVIEW",
        "metrics":metrics,"paired_loss":paired,"coverage":coverage,"rankings":ranks,
        "counts":{"tuning_fold_category_origins":len(tuning_folds()),"common_keys_per_model":len(keyrecords),
            "forecast_values":len(common),"models":len(MODELS),"baseline_paths":len(tuning_folds())*2,
            "ETS_paths":len(tuning_folds()),"ML_paths":len(tuning_folds())},"common_keys_sha256":digest(keyrecords),
        "protocol_roles":{"H28":"PRIMARY","H56":"SENSITIVITY_NOT_POOLED"},"reference":REFERENCE,
        "units":UNITS,"provenance":"SYNTHETIC_CATEGORY_TARGET_NOT_REAL_OU_ACCURACY",
        "access_events":{f"H{h}":ledger.events for h,ledger in ledgers.items()},
        "outcome_cutoffs":{"H28":449,"H56":533},"final_test":"LOCKED",
        "timestamp_display_policy":"PANDAS_UTC_JSON_SUB_MICROSECOND_TRUNCATION_ONLY;PROTOCOL_CUTOFF_UNCHANGED",
        "final_test_metrics":"DEFERRED_FINAL_TEST_LOCKED","calibration_diagnostic_scoring":"NOT_RUN",
        "A-011_course_tolerance":"NOT_VERIFIED_NOT_APPLICABLE_TO_CATEGORY_ARTIFACTS",
        "power":"NOT_ESTIMATED","n_effective":"UNKNOWN","final_model_promotion":"NOT_RUN",
        "OULAD_2014_sensitivity":"NOT_RUN_OPTIONAL","model_runtime_ledger":runtimes,
        "runtime_versions":checked["runtime_versions"],"source_hashes":checked["source_hashes"],
        "protected_before_sha256":pins,"protected_after_sha256":after,"runtime_seconds":time.perf_counter()-start}
    result["semantic_sha256"]=digest(semantic_view(result))
    return result


def prepared_report():
    return """# TASK-206 — PREPARED_NOT_EVALUATED

TASK-206 IMPLEMENTED_PENDING_USER_RUN;E-209..E-212 NOT_VERIFIED. No real-data evaluation,model retraining or final promotion during preparation. TASK-207 NOT_RUN.

Four models:naive,seasonal_naive_7(reference),ETS_ANN_SES_FIXED_ALPHA_0.2,HistGradientBoostingRegressor_fixed_seed42. Only frozen ETS/ML forecasts read;24baseline paths deterministically regenerated from own origin prefixes and checked against TASK-203 report transport hashes. Identical common keys required;missing/duplicate/extra predictions FAIL_CLOSED,no inner-join shrinkage or zero fill.

Primary H28:origins365/393/421,cutoff449. Sensitivity H56:365/421/477,cutoff533. Protocols scored separately,never pooled for ranking/independence. Planned12fold-category origins/504target keys per model/2016forecast values. These are expected geometry,not completed evaluation counts. AccessLedger tuning authorization precedes label I/O;exact per-category/window predicates,no labels after each protocol freeze. Dates overlapping another protocol's calibration window remain explicitly scoped to that protocol's tuning schedule.

MAE/RMSE in registrations/category/day;MAPE% only positive actuals,counts/zero/coverage reported,all-zero undefined/null,coverage<20% LOW_COVERAGE. Micro equal forecast keys;macro equal category mean loss,RMSE=sqrt(mean category MSE),never mean RMSE. Macro MAPE undefined if any category MAPE undefined;coverage/sums remain pooled and macro_category_coverage explicit. Metrics per category,origin,horizon-day,protocol micro/macro;paired absolute losses per origin against seasonal_naive_7,wins/ties/losses with tie_atol1e-12. Descriptive tuning rankings only,power NOT_ESTIMATED,no statistical-superiority claim.

ADR-020 category primary respected. Legacy course-level A-011 NOT_VERIFIED_NOT_APPLICABLE_TO_CATEGORY_ARTIFACTS;category comparisons do not certify course tolerance. Per-course acceptance and final-test metrics DEFERRED_FINAL_TEST_LOCKED;M2/G6 not approved. Synthetic accuracy cannot be described as real OU learner accuracy.2014 post-freeze sensitivity NOT_RUN_OPTIONAL. Rubric/submission PENDING,Q-011 ASSUMED,cloud/publication DEFERRED.

Manual runner:scripts/run_task206_evaluation.py --dry-run(no scores/writes/target column reads) or --run --output-dir a new directory. Existing directories rejected. User run writes summary.json,model-comparison.json,metrics.json/csv,paired-loss.json/csv,coverage.json/csv,model-comparison.md,checksums.json,run.log. External tee console log must be outside run.log. Exact3macOS command blocks and preparation evidence are in specs/review-report.md. Semantic replay excludes measured runtime/start/finish fields only. STOP_BEFORE_TASK206_USER_RUN.
"""


def render_report(result):
    return ("# TASK-206 — Tuning-only evaluation, pending review\n\n"
        "No final promotion;final test LOCKED. Category-primary SYNTHETIC metrics only.\n"
        "Course-level A-011 NOT_VERIFIED_NOT_APPLICABLE_TO_CATEGORY_ARTIFACTS;power NOT_ESTIMATED.\n\n"
        "[Machine result](model-comparison.json),[metrics](metrics.csv),[paired losses](paired-loss.csv),[coverage](coverage.csv).\n\n"
        + "```json\n"+json.dumps({k:v for k,v in result.items() if k not in ("metrics","coverage","paired_loss",
            "protected_before_sha256","protected_after_sha256","model_runtime_ledger")},ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n```\n")
