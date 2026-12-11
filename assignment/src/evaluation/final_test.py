"""TASK-208 one-shot final evaluation under owner approvals 208-A and 208-B.

Old model/metric/interval artifacts stay immutable. The adapter authorizes test
folds explicitly, then reuses frozen single-history fits and metric arithmetic.
Tests use fixtures; an existing execution directory always prevents a rerun.
"""
from __future__ import annotations

from datetime import datetime, timezone
import importlib.metadata
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from src.evaluation import metrics as met, splits as sp
from src.features import build as fe
from src.models import baselines as bs, classical as ets, ml, intervals as it

VERSION = "TASK208-approved-final-v1"
WINDOWS = ((28, 955), (56, 955), (28, 983))
SOURCES = ("src/evaluation/final_test.py", "tests/test_final_test.py", "scripts/run_task208_final_test.py")
CI = "NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS"
APPROVALS = {
    "APPROVAL-208-A": "Exact final-test unlock/read/new origin955 fits/predict/score; H28 955 and983, H56 955; frozen recipes only",
    "APPROVAL-208-B": "Separate H28 origin983 refit with mature history<=983; targets984..1011; no outcome-driven changes",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def now():
    return datetime.now(timezone.utc).isoformat()


def write(path, value):
    it.write_new(path, value)


def csv_bytes(frame):
    return frame.to_csv(index=False, lineterminator="\n", float_format="%.17g").encode()


def final_folds():
    return [sp.Fold(h, "test", o, c).validate() for h, o in WINDOWS for c in fe.MEMBERS]


def expected_keys():
    return pd.DataFrame([dict(scenario_id=f.scenario_id, protocol=f"H{f.horizon}",
        category=f.category, origin=f.origin, horizon_day=d, target_date=sp.index_day(f.origin+d))
        for f in final_folds() for d in range(1, f.horizon+1)])


def align(forecasts, labels):
    """Strict full expected support BEFORE join; never shrink or impute."""
    expected = expected_keys()
    for frame in (forecasts, labels):
        require(set(met.KEYS).issubset(frame) and not frame[met.KEYS].isna().any().any(), "Invalid keys")
        require(frame.origin.dtype.kind in "iu" and frame.horizon_day.dtype.kind in "iu", "Noninteger keys")
        require(pd.api.types.is_datetime64_ns_dtype(frame.target_date.dtype), "Invalid dates")
    support = met._support(expected)
    require(set(forecasts.model) == set(met.MODELS), "Four frozen models required")
    require(not forecasts.duplicated([*met.KEYS, "model"]).any(), "Duplicate forecasts")
    for model in met.MODELS:
        require(met._support(forecasts.loc[forecasts.model.eq(model)]) == support, "Unequal forecast support")
    require(not labels.duplicated(met.KEYS).any() and met._support(labels) == support, "Unequal label support")
    met._numbers(forecasts.prediction)
    met._numbers(labels.actual, counts=True)
    common = forecasts.merge(labels, on=met.KEYS, how="left", validate="many_to_one")
    require(len(common) == 896 and common.actual.notna().all(), "Join changed support")
    return common.sort_values([*met.KEYS, "model"]).reset_index(drop=True)


def preflight(root):
    """Hashes/receipts/schema only: zero semantic target reads and zero fits."""
    root = Path(root)
    recipe = it.load_recipe(root, root/it.RECIPE)
    context = json.loads((root/it.CONTEXT).read_text())
    closure = json.loads((root/"reports/task207-closure/verification.json").read_text())
    require(closure["TASK207"] == "DONE" and closure["E215_PRE_FINAL_TEST"] == "PASS", "TASK207 not closed")
    tasks = (root/"specs/tasks.md").read_text()
    for task in ("TASK-206", "TASK-207"):
        row = next(x for x in tasks.splitlines() if x.startswith(f"| {task} |"))
        require("| DONE |" in row, task+" not DONE")
    require(closure["final_test"] == "LOCKED", "Prior final-test consumption")
    require(not list(root.glob("reports/task208-run*")), "Prior TASK208 run exists: inspect consumption; no automatic rerun")
    # Legacy locked rows must contain no forecasts/fits/scores.
    for path, implementation in (("reports/ml-models.json", ml), ("reports/classical-models.json", ets)):
        doc = json.loads((root/path).read_text())
        require(doc["recipe"] == implementation.recipe(), "Frozen parameters differ")
        require(bs.fingerprint(implementation.recipe()) == doc["recipe_sha256"], "Recipe SHA mismatch")
        require(doc["final_test"] == "LOCKED" and doc["outcome_reads"] == 0, "Prior model test consumption")
        locked = [r for r in doc["rows"] if r["stage"] == "test"]
        require(len(locked) == 6 and all(r["forecast"] is None and r["params"] is None
            and r["runtime_seconds"] is None for r in locked), "Previously fitted test rows")
    require(recipe["selection"]["model"] == ml.MODEL, "Selected model changed")
    manifest = json.loads((root/"reports/backtest-manifest.json").read_text())
    require([r["fold_id"] for r in manifest["rows"] if r["stage"] == "test"] ==
            [f.fold_id for f in sp.folds() if f.stage == "test"], "Test schedule drift")
    pins = dict(closure["immutable_predecessor_hashes"])
    pins.update(context["execution_source_hashes"])
    pins.update(context["authorized_governance_hashes"])
    for entry in context["freeze_snapshots"].values():
        pins[entry["path"]] = entry["sha256"]
    # Freeze all extant receipts, including actual closure replay output.
    for folder in ("reports/task207-closure", "reports/task206-run", "reports/task206-checks"):
        for path in sorted((root/folder).rglob("*")):
            if path.is_file():
                pins[str(path.relative_to(root))] = fe.sha256(path)
    it.verify_pins(root, pins)
    source_hashes = {p: fe.sha256(root/p) for p in SOURCES}
    schema = pq.read_schema(root/fe.OUTPUT)
    require(len(schema) == 14 and str(schema.field(fe.TARGET).type) == "int64", "Feature schema changed")
    cal = json.loads((root/"reports/task207-closure/intervals-chronological.json").read_text())
    require(cal["recipe_sha256"] == recipe["recipe_sha256"] and cal["final_test"] == "LOCKED", "Calibration ancestry conflict")
    require(len(cal["calibration_residuals"]) == 288 and sum(map(len, cal["calibration_residuals"].values())) == 3072,
            "Calibration counts differ")
    require(all(r["max_label_index"] == r["origin"]+int(k.split(":")[0][1:]) < 956
        for k, rows in cal["calibration_residuals"].items() for r in rows), "Final labels in calibration")
    return dict(version=VERSION, status="PREFLIGHT_PASS_NO_TEST_ACCESS", verified_utc=now(),
        approvals=APPROVALS, protocol=[dict(horizon=h, origin=o, start=o+1, end=o+h) for h,o in WINDOWS],
        protected_before_sha256=pins, source_hashes=source_hashes, recipe_sha256=recipe["recipe_sha256"],
        context_sha256=context["context_sha256"], recipe_file_sha256=fe.sha256(root/it.RECIPE),
        selected_model=ml.MODEL, selection="FROZEN_H28_TUNING_NO_TEST_RESELECTION", random_seed=42,
        target_reads=0, final_test_previously_consumed="NO_EVIDENCE_IN_CURRENT_VERIFIED_WORKSPACE",
        historical_blinding="NOT_VERIFIED_NOT_CLAIMED", reserve="1012..1095_UNUSED",
        runtime_versions={p: importlib.metadata.version(p) for p in
            ("numpy", "pandas", "pyarrow", "scikit-learn", "statsmodels", "threadpoolctl")})


class ApprovedAccess:
    """Exact owner scope plus shared monotonic as-of clock; guard BEFORE I/O."""
    def __init__(self, checked, emit=lambda event: None):
        require(checked["status"] == "PREFLIGHT_PASS_NO_TEST_ACCESS" and checked["approvals"] == APPROVALS,
                "Missing approvals/preflight")
        self.clock = 955
        self.emit = emit
        self.constructed = set()
        self.ledgers = {}
        for h, p in sp.PROTOCOLS.items():
            ledger = sp.AccessLedger(h)
            ledger.freeze_recipe(checked["recipe_sha256"], knowledge_cutoff=p.freeze)
            ledger.complete_calibration(checked["protected_before_sha256"]["reports/task207-closure/intervals-chronological.json"])
            ledger.unlock_final_test(checked["protected_before_sha256"]["reports/task207-closure/verification.json"],
                                     recipe_digest=checked["recipe_sha256"])
            self.ledgers[h] = ledger
            for event in ledger.events:
                self.emit(dict(event, horizon=h, declaration="EXISTING_VERIFIED_RECEIPTS_NOW_OWNER_AUTHORIZED"))

    def advance(self, clock):
        require(type(clock) is int and self.clock <= clock <= 1011, "Clock rewind/reserve forbidden")
        self.clock = clock

    def authorize(self, fold, purpose):
        fold.validate()
        require(fold.stage == "test" and (fold.horizon, fold.origin) in WINDOWS, "Unauthorized window/stage")
        if purpose == "history":
            require(self.clock == fold.origin, "Wrong fit as-of")
            sp._allow_prefix(fold, self.ledgers[fold.horizon])
            end = fold.origin
        else:
            require(purpose == "labels" and (fold.horizon, fold.origin) in self.constructed, "Forecasts/bands not constructed")
            require(self.clock == fold.origin+fold.horizon, "Outcome not mature at exact scoring clock")
            self.ledgers[fold.horizon].authorize(fold, "final_evaluation", self.clock)
            end = self.clock
        self.emit(dict(event="TARGET_IO_AUTHORIZED", purpose=purpose, fold_id=fold.fold_id,
                       horizon=fold.horizon, origin=fold.origin, category=fold.category,
                       clock=self.clock, start=0 if purpose == "history" else fold.origin+1, end=end,
                       approval="APPROVAL-208-B" if fold.origin == 983 and purpose == "history" else "APPROVAL-208-A"))


def read_history(root, fold, access):
    access.authorize(fold, "history")
    filters = [("scenario_id", "=", fold.scenario_id), ("published_domain", "=", fold.category)]
    path = Path(root)/fe.OUTPUT
    cols = [*fe.KEYS, "time_index", "event_known_at", *fe.FLAGS, "member_count"]
    calendar = pq.read_table(path, columns=cols, filters=filters+[("time_index", "<=", fold.origin+fold.horizon)]).to_pandas()
    prefix = pq.read_table(path, columns=[*fe.KEYS, fe.TARGET],
                           filters=filters+[("time_index", "<=", fold.origin)]).to_pandas()
    require(len(prefix) == fold.origin+1, "Incomplete prefix")
    data = calendar.merge(prefix, on=fe.KEYS, how="left", validate="one_to_one").sort_values("time_index")
    require(data.loc[data.time_index.gt(fold.origin), fe.TARGET].isna().all(), "Future targets in model input")
    return data


def predict(data, fold):
    """Caller has authorized and physically bounded I/O; no fake non-test fold."""
    origin = sp.index_day(fold.origin)
    frames, receipts = [], []
    for model in met.MODELS:
        start = time.perf_counter()
        if model in bs.MODELS:
            frame = bs.forecast_history(data, origin=origin, horizon=fold.horizon, model=model)
            receipt = dict(fit_status="BASELINE_NO_FIT", forecast=bs.serialize_forecast(frame))
        else:
            receipt = (ets if model == ets.MODEL else ml).fit_history(data, origin=origin, horizon=fold.horizon)
            require(receipt.get("classical_success", receipt.get("ml_success")) is True,
                    "Fit failed; preserve evidence and stop: "+str(receipt.get("error")))
        points = receipt["forecast"]["rows"]
        require(len(points) == fold.horizon and all(p["model"] == model and p["origin"] == fold.origin
            and p["horizon"] == fold.horizon and p["horizon_day"] == d
            and p["published_domain"] == fold.category and p["scenario_id"] == fold.scenario_id
            and pd.Timestamp(p["date"]) == sp.index_day(fold.origin+d) for d,p in enumerate(points,1)), "Invalid forecast identity")
        values = met._numbers([p["prediction"] for p in points])
        rows = [dict(scenario_id=fold.scenario_id, protocol=f"H{fold.horizon}", category=fold.category,
            origin=fold.origin, horizon_day=d, target_date=sp.index_day(fold.origin+d),
            model=model, prediction=float(v)) for d,v in enumerate(values,1)]
        frames.extend(rows)
        receipts.append({**{k:v for k,v in receipt.items() if k != "forecast"},
            "fold_id":fold.fold_id, "model":model, "history_max_index":fold.origin,
            "runtime_seconds":time.perf_counter()-start,
            "transport_metadata":receipt["forecast"]["metadata"], "forecast_digest":it.digest(rows_to_json(rows))})
    return frames, receipts


def rows_to_json(rows):
    return json.loads(pd.DataFrame(rows).to_json(orient="records", date_format="iso", double_precision=15))


def construct_bands(points, horizon, origin, calibration):
    """Aggregate points before quantile, without loading any test actuals."""
    require(set(points) == set(fe.MEMBERS), "Both categories required")
    groups = {c: met._numbers(v) for c,v in points.items()}
    require(all(len(v) == horizon for v in groups.values()), "Wrong point support")
    groups["ALL_DOMAINS"] = sum(groups.values())
    bands = []
    for group, values in groups.items():
        for unit, path in (("daily", values), ("week", values.reshape(-1,7).sum(axis=1))):
            for position, point in enumerate(path,1):
                scope = f"H{horizon}:{group}:{unit}:{position}"
                entries = calibration[scope]
                require(all(r["max_label_index"] < 956 for r in entries), "Test calibration forbidden")
                mature = [r for r in entries if r["origin"]+horizon <= origin]
                band = it.interval(float(point), [r["error"] for r in mature])
                bands.append(dict(scope=scope, group=group, unit=unit, position=position, horizon=horizon,
                    origin=origin, constructed_as_of_index=origin, calibration_max_label=max(r["max_label_index"] for r in mature),
                    calibration_digest=it.digest(mature), **band))
    return bands


def score_bands(bands, actual):
    scored = []
    for b in bands:
        values = (sum(np.asarray(v) for v in actual.values()) if b["group"] == "ALL_DOMAINS" else np.asarray(actual[b["group"]]))
        if b["unit"] == "week":
            values = values.reshape(-1,7).sum(axis=1)
        value = float(values[b["position"]-1])
        scored.append(dict(b, actual=value, covered=None if b["lower"] is None else b["lower"] <= value <= b["upper"],
            width=None if b["lower"] is None else b["upper"]-b["lower"], scored_as_of_index=b["origin"]+b["horizon"]))
    return scored


def interval_summary(rows):
    output = []
    for (h,g,u), group in pd.DataFrame(rows).groupby(["horizon", "group", "unit"], sort=True):
        widths = group.width.dropna().to_numpy(dtype=float)
        n = int(group.origin.nunique())
        output.append(dict(horizon=int(h), group=g, unit=u, n_intervals=len(group), n_origin_blocks=n,
            available=int(group.covered.notna().sum()), unavailable=int(group.covered.isna().sum()),
            coverage=float(group.covered.dropna().astype(float).mean()) if group.covered.notna().any() else None,
            width_mean=float(widths.mean()) if len(widths) else None,
            width_quantiles=dict(zip(("min","p25","p50","p75","max"), np.quantile(widths,[0,.25,.5,.75,1]).tolist())) if len(widths) else None,
            K=sorted(int(k) for k in group.K.unique()),
            n_effective_min=None if group.n_effective.isna().all() else float(group.n_effective.min()),
            n_effective_max=None if group.n_effective.isna().all() else float(group.n_effective.max()),
            states={str(k):int(v) for k,v in group.status.value_counts().items()},
            coverage_ci=dict(lower=None, upper=None, status=CI, n_origin_blocks=n),
            independence="NOT_ESTABLISHED", nominal_validity="NOT_CERTIFIED"))
    return output


def execute(root, checked, output):
    """One attempt only. Any failure leaves durable evidence and no retry."""
    root, output = Path(root), Path(output)
    require(not output.exists(), "Existing execution evidence: no overwrite/rerun")
    it.verify_pins(root, checked["protected_before_sha256"])
    it.verify_pins(root, checked["source_hashes"])
    output.mkdir()
    write(output/"manifest.json", checked)
    events = []
    def emit(event):
        record = dict(sequence=len(events), **event)
        events.append(record)
        with (output/"evaluation.log").open("a") as log:
            log.write(json.dumps(record, sort_keys=True, allow_nan=False)+"\n")
    started = now()
    try:
        access = ApprovedAccess(checked, emit)
        calibration = json.loads((root/"reports/task207-closure/intervals-chronological.json").read_text())["calibration_residuals"]
        forecasts, labels, fits, scored = [], [], [], []
        pending = {}
        # At955, BOTH horizons' points and bands are saved before ANY test label.
        for clock in (955, 983, 1011):
            access.advance(clock)
            # Mature previously constructed windows; no metrics influence refit.
            for h,o in WINDOWS:
                if o+h != clock:
                    continue
                actual = {}
                for cat in fe.MEMBERS:
                    fold = sp.Fold(h,"test",o,cat)
                    access.authorize(fold,"labels")
                    filters = [("scenario_id","=",fold.scenario_id),("published_domain","=",cat),
                               ("time_index",">=",o+1),("time_index","<=",o+h)]
                    frame = pq.read_table(root/fe.OUTPUT, columns=[*fe.KEYS,"time_index",fe.TARGET], filters=filters).to_pandas().sort_values("time_index")
                    require(frame.time_index.tolist() == list(range(o+1,o+h+1)), "Incomplete test labels")
                    require(frame.date.eq(sp.ANCHOR+pd.to_timedelta(frame.time_index,unit="D")).all(), "Label calendar mismatch")
                    actual[cat] = met._numbers(frame[fe.TARGET], counts=True)
                    labels.extend(dict(scenario_id=fold.scenario_id, protocol=f"H{h}", category=cat, origin=o,
                        horizon_day=d, target_date=sp.index_day(o+d), actual=int(y)) for d,y in enumerate(actual[cat],1))
                scored.extend(score_bands(pending[(h,o)],actual))
            for h,o in WINDOWS:
                if o != clock:
                    continue
                paths = {}
                for cat in fe.MEMBERS:
                    fold = sp.Fold(h,"test",o,cat)
                    rows, receipts = predict(read_history(root,fold,access),fold)
                    forecasts.extend(rows); fits.extend(receipts)
                    paths[cat] = [r["prediction"] for r in rows if r["model"] == ml.MODEL]
                    emit(dict(event="FROZEN_FAMILY_FORECASTS_COMPLETED", horizon=h, origin=o, category=cat,
                              history_max=o, predictions=len(rows), fits=receipts))
                bands = construct_bands(paths,h,o,calibration)
                pending[(h,o)] = bands
                write(output/f"constructed-H{h}-o{o}.json", dict(points=rows_to_json([r for r in forecasts if r["origin"]==o and r["protocol"]==f"H{h}"]), bands=bands))
                access.constructed.add((h,o))
                emit(dict(event="POINTS_AND_INTERVALS_PERSISTED_BEFORE_LABELS", horizon=h, origin=o, clock=clock,
                          count=len(bands), digest=it.digest(bands)))
        common = align(pd.DataFrame(forecasts),pd.DataFrame(labels))
        metrics, paired = met.score_common(common), met.paired_losses(common)
        intervals = dict(rows=scored, summary=interval_summary(scored), policy=it.POLICY,
            policy_snapshot_note="Original policy final_test=LOCKED remains immutable; execution authorized separately by208A/B",
            status="EXPLORATORY", credible_coverage_ci=CI, test_residuals_used_for_calibration=False)
        require(len(common)==896 and len(scored)==384 and len(fits)==24, "Wrong run counts")
        require(all(r["status"]=="EXPLORATORY" and r["interval_level"] is None for r in scored), "Unexpected interval promotion")
        it.verify_pins(root,checked["protected_before_sha256"])
        it.verify_pins(root,checked["source_hashes"])
        for name, frame in (("final-forecasts.csv",common.rename(columns={"category":"published_domain"})),
                            ("final-metrics.csv",pd.DataFrame(metrics)),("final-paired-loss.csv",pd.DataFrame(paired))):
            with (output/name).open("xb") as stream:
                stream.write(csv_bytes(frame))
        write(output/"final-intervals.json",intervals)
        write(output/"fit-receipts.json",fits)
        summary = dict(version=VERSION, status="EXECUTION_PASS_PENDING_OUTPUT_VERIFICATION", started_utc=started,
            finished_utc=now(), forecast_values=len(common), keys_per_model=224, intervals=len(scored),
            metric_rows=len(metrics), paired_rows=len(paired), successful_ETS_fits=6, successful_ML_fits=6,
            failed_fits=0, fallback_fits=0, source_integrity="MATCH", selected_model=ml.MODEL,
            model_reselection=False, final_test="CONSUMED_EXACT_APPROVED_PROTOCOL_NO_RETRY",
            temporal_blocks=dict(H28=2,H56=1), interval_summary=intervals["summary"],
            protocol_metrics=[r for r in metrics if r["scope"] in ("protocol_micro","protocol_macro_category")],
            access_events=events, recipe_sha256=checked["recipe_sha256"], coverage_ci=CI,
            owner_G6="PENDING", TASK301="TODO_NOT_AUTHORIZED")
        write(output/"summary.json",summary)
        return summary
    except Exception as error:
        emit(dict(event="FAILED_STOP_NO_RETRY",error_type=type(error).__name__,message=str(error)))
        write(output/"failure.json",dict(status="STOP_TASK208_TECHNICAL_FAILURE", error=str(error),
            events=events, finished_utc=now(), final_labels_may_have_been_accessed=True))
        raise


def verify_saved(root, output):
    """Read-only assertions over the ONE saved run; no fit/forecast/evaluation replay."""
    root, output = Path(root), Path(output)
    manifest = json.loads((output/"manifest.json").read_text())
    it.verify_pins(root, manifest["protected_before_sha256"])
    it.verify_pins(root, manifest["source_hashes"])
    common = pd.read_csv(output/"final-forecasts.csv", parse_dates=["target_date"]).rename(columns={"published_domain":"category"})
    labels = common.loc[common.model.eq(met.REFERENCE), [*met.KEYS,"actual"]]
    checked = align(common.drop(columns="actual"),labels)
    scores = pd.read_csv(output/"final-metrics.csv")
    paired = pd.read_csv(output/"final-paired-loss.csv")
    scopes = {"category":["category"], "category_origin":["category","origin"],
        "category_horizon_day":["category","horizon_day"], "protocol_micro":[],
        "protocol_macro_category":[], "origin_micro":["origin"], "origin_macro_category":["origin"],
        "horizon_day_micro":["horizon_day"], "horizon_day_macro_category":["horizon_day"]}
    def selected(row, columns):
        mask = checked.protocol.eq(row.protocol) & checked.model.eq(row.model)
        for column in columns:
            mask &= checked[column].eq(getattr(row,column))
        return checked.loc[mask]
    for row in scores.itertuples():
        group = selected(row,scopes[row.scope])
        assert len(group) == row.n_pairs
        positive = group.actual.gt(0)
        assert positive.sum() == row.n_positive and (~positive).sum() == row.n_zero
        assert np.isclose(row.coverage, positive.mean())
        parts = [g for _,g in group.groupby("category")] if "macro_category" in row.scope else [group]
        mae = np.mean([np.abs(g.actual-g.prediction).mean() for g in parts])
        rmse = np.sqrt(np.mean([np.square(g.actual-g.prediction).mean() for g in parts]))
        assert np.isclose(row.mae,mae,rtol=1e-12,atol=1e-12) and np.isclose(row.rmse,rmse,rtol=1e-12,atol=1e-12)
        if any(not g.actual.gt(0).any() for g in parts):
            assert pd.isna(row.mape) and row.mape_status == "UNDEFINED"
        else:
            mape = np.mean([(100*np.abs(g.loc[g.actual.gt(0),"actual"]-g.loc[g.actual.gt(0),"prediction"])/g.loc[g.actual.gt(0),"actual"]).mean() for g in parts])
            assert np.isclose(row.mape,mape,rtol=1e-12,atol=1e-12)
    reference = checked.loc[checked.model.eq(met.REFERENCE), [*met.KEYS,"prediction"]].rename(columns={"prediction":"reference_prediction"})
    for row in paired.itertuples():
        group = selected(row,scopes[row.scope]).merge(reference,on=met.KEYS,validate="one_to_one")
        delta = np.abs(group.actual-group.prediction)-np.abs(group.actual-group.reference_prediction)
        assert len(group)==row.n_pairs and group.origin.nunique()==row.n_origin_blocks
        assert np.isclose(row.delta_mae, delta.mean(),atol=1e-12)
        ties = np.isclose(delta,0,atol=1e-12,rtol=0)
        assert (int(((delta<0)&~ties).sum()),int(ties.sum()),int(((delta>0)&~ties).sum())) == (row.wins,row.ties,row.losses)
    interval_doc = json.loads((output/"final-intervals.json").read_text())
    cal = json.loads((root/"reports/task207-closure/intervals-chronological.json").read_text())["calibration_residuals"]
    for band in interval_doc["rows"]:
        h,o = band["horizon"],band["origin"]
        group = checked.loc[checked.model.eq(ml.MODEL)&checked.protocol.eq(f"H{h}")&checked.origin.eq(o)]
        if band["group"] != "ALL_DOMAINS":
            group = group.loc[group.category.eq(band["group"])]
        pos = band["position"]
        group = group.loc[group.horizon_day.eq(pos) if band["unit"]=="daily" else group.horizon_day.between(7*(pos-1)+1,7*pos)]
        assert np.isclose(band["point"], group.prediction.sum(),rtol=1e-12,atol=1e-12)
        assert band["actual"] == group.actual.sum()
        entries = [r for r in cal[band["scope"]] if r["origin"]+h<=o]
        assert len(entries)==band["K"]==(18 if h==28 else 7)
        assert all(r["max_label_index"]<956 and r["max_label_index"]<=o for r in entries)
        errors = sorted(abs(r["error"]) for r in entries)
        rank = int(np.ceil((len(entries)+1)*.9))
        q = errors[rank-1] if rank<=len(entries) else float(np.quantile(errors,.9,method="higher"))
        assert band["q"] == q
        assert band["lower"] == max(0,int(np.floor(band["point"]-q))) and band["upper"] == int(np.ceil(band["point"]+q))
        assert band["covered"] == (band["lower"]<=band["actual"]<=band["upper"])
        assert band["width"] == band["upper"]-band["lower"]
        assert band["status"] == "EXPLORATORY" and band["interval_level"] is None
    summary = json.loads((output/"summary.json").read_text())
    events = summary["access_events"]
    ios = [e for e in events if e["event"]=="TARGET_IO_AUTHORIZED"]
    assert all(e["end"]<=1011 for e in ios) and all(a["clock"]<=b["clock"] for a,b in zip(ios,ios[1:]))
    assert len(ios)==12 and len(interval_doc["rows"])==384
    for h,o in WINDOWS:
        construct = next(e for e in events if e["event"]=="POINTS_AND_INTERVALS_PERSISTED_BEFORE_LABELS" and e["horizon"]==h and e["origin"]==o)
        assert all(construct["sequence"]<e["sequence"] for e in ios if e["purpose"]=="labels" and e["horizon"]==h and e["origin"]==o)
    receipts = json.loads((output/"fit-receipts.json").read_text())
    assert len(receipts)==24 and sum(r["model"]==ml.MODEL for r in receipts)==6
    for receipt in receipts:
        if receipt["model"]==ml.MODEL:
            state=receipt["training"]
            assert pd.Timestamp(state["training_date_max"])==sp.index_day(receipt["history_max_index"])
            assert pd.Timestamp(state["training_feature_as_of_max"])<sp.index_day(receipt["history_max_index"])
            assert receipt["params"]==ml.recipe()["params"] or all(receipt["params"][k]==v for k,v in ml.recipe()["params"].items())
    return dict(status="PASS", assertions="all saved metrics/paired deltas/support/intervals/chronology/fit-state/integrity",
        forecast_values=len(checked), keys_per_model=224, metric_rows=len(scores), paired_rows=len(paired),
        intervals=384, protected_MATCH=len(manifest["protected_before_sha256"]),
        source_MATCH=len(manifest["source_hashes"]), output_hashes={p.name:fe.sha256(p) for p in sorted(output.iterdir()) if p.is_file()},
        verified_utc=now(), final_test_rerun=False, model_training_rerun=False)
