"""TASK301 local, immutable forecast-snapshot serving. No fits or target I/O."""
from __future__ import annotations

from contextlib import asynccontextmanager
from copy import deepcopy
import json
import math
from pathlib import Path
import re
from typing import Literal
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator

from src.features import build as fe
from src.models import intervals as it, ml
from src.evaluation import splits as sp

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = "reports/task301-checks/serving-manifest.json"
VERSION = "TASK301-local-artifact-v1"
CI = "NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS"
RANK = {"CALIBRATED": 0, "EXPLORATORY": 1, "UNAVAILABLE": 2}


class APIError(Exception):
    def __init__(self, status, code, message, details=None):
        self.status, self.code, self.message, self.details = status, code, message, details or {}


def origin_index(value):
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        stamp = pd.Timestamp(value)
    else:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T23:59:59\.999999(?:\d{1,3})?(?:Z|\+00:00)", value):
            raise ValueError("Use ISO date or UTC end-of-day timestamp")
        aware = pd.Timestamp(value)
        stamp = aware.tz_convert("UTC").tz_localize(None).normalize()
    return int((stamp-sp.ANCHOR).days)


class Grouping(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    level: str = Field(max_length=32)
    code: str = Field(min_length=1, max_length=64)


class ForecastRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    scenario_id: Literal["SIM_42_MAIN"] = "SIM_42_MAIN"
    grouping: Grouping
    as_of: str
    horizon_days: StrictInt = Field(default=28, ge=1, le=56)
    interval_mode: Literal["prefer_calibrated", "require_calibrated"] = "prefer_calibrated"
    expected_model_version: str | None = Field(default=None, max_length=200)
    expected_data_version: str | None = Field(default=None, max_length=200)
    expected_mapping_version: str | None = Field(default=None, max_length=200)

    @field_validator("as_of")
    @classmethod
    def valid_as_of(cls, value):
        origin_index(value)
        return value


def unavailable(point, count=0, reason="INSUFFICIENT_MATURE_CALIBRATION"):
    return dict(point=point, lower=None, upper=None, status="UNAVAILABLE", interval_level=None,
        target_level=.9, K=count, n_effective=None, reasons=[reason])


def fingerprint(path):
    stat = path.stat()
    return (stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)


class ForecastStore:
    def __init__(self, catalog, calibration, metadata, *, root=None, signatures=None):
        self.catalog, self.calibration, self.metadata = deepcopy(catalog), deepcopy(calibration), deepcopy(metadata)
        self.root, self.signatures = root, signatures or {}

    @classmethod
    def from_root(cls, root):
        root = Path(root)
        manifest = json.loads((root/MANIFEST).read_text())
        it.require(manifest["version"] == VERSION, "Serving manifest version mismatch")
        it.verify_pins(root, manifest["input_hashes"])
        recipe = it.load_recipe(root, root/it.RECIPE)
        it.require(recipe["selection"]["model"] == ml.MODEL and
            manifest["recipe_sha256"] == recipe["recipe_sha256"], "Selected recipe conflict")
        document = json.loads((root/"reports/ml-models.json").read_text())
        it.require(document["recipe"] == ml.recipe() and document["recipe_sha256"] == manifest["model_recipe_sha256"], "ML recipe drift")
        features = json.loads((root/fe.MANIFEST).read_text())
        it.require(features["members"] == {k:list(v) for k,v in fe.MEMBERS.items()} and
            features["mapping_version"] == fe.MAPPING_VERSION and features["published_domain_source"] == fe.DOMAIN_SOURCE,
            "Published mapping drift")
        it.require(fe.sha256(root/fe.OUTPUT) == manifest["data_version"] == features["output_sha256"], "Data version drift")
        mapping = fe.mapping_from_document(root/"docs/metadata/module-domain.md")
        it.require(mapping.set_index("course_code").published_domain.to_dict() == fe.DOMAINS, "Mapping not7/7")
        catalog = {}
        def add(h, o, cat, points, source):
            it.require(h in (28,56) and cat in fe.MEMBERS and o >= sp.PROTOCOLS[h].freeze, "Invalid served scope")
            it.require(len(points)==h, "Incomplete served point path")
            values = []
            for d,p in enumerate(points,1):
                it.require(p["origin"]==o and p["horizon_day"]==d and p["scenario_id"]=="SIM_42_MAIN"
                    and p["model"]==ml.MODEL and p.get("published_domain",p.get("category"))==cat
                    and pd.Timestamp(p.get("date",p.get("target_date")))==sp.index_day(o+d), "Point identity conflict")
                it.require(p.get("horizon",h)==h and p.get("protocol",f"H{h}")==f"H{h}", "Point protocol conflict")
                value=p["prediction"]
                it.require(type(value) in (int,float) and math.isfinite(value) and value>=0, "Invalid served prediction")
                values.append(float(value))
            key=(h,o,cat)
            it.require(key not in catalog, "Duplicate served path")
            digest=it.digest(values)
            catalog[key]=dict(points=values, training_cutoff=o, source=source,
                model_version=f"{ml.VERSION}:{manifest['model_recipe_sha256'][:12]}:H{h}:o{o}:{digest[:12]}")
        for row in document["rows"]:
            if row["stage"] not in ("calibration","diagnostic"):
                continue
            h,o,cat=row["horizon"],row["origin"],row["published_domain"]
            it.require(row["ml_success"] and row["forecast"]["metadata"]["future_actuals_used"] is False, "Invalid model history")
            it.require(pd.Timestamp(row["training"]["training_date_max"])==sp.index_day(o)
                and pd.Timestamp(row["training"]["training_feature_as_of_max"])<sp.index_day(o), "Future-trained artifact")
            for point in row["forecast"]["rows"]:
                stamp=pd.Timestamp(point["as_of_utc"])
                it.require(stamp.tzinfo is not None and stamp.floor('us')==fe.end_of_day(sp.index_day(o)).floor('us'), "Forecast as-of mismatch")
            add(h,o,cat,row["forecast"]["rows"],"TASK205_FROZEN_NON_TEST")
        receipts = json.loads((root/"reports/task208-run/fit-receipts.json").read_text())
        for h,o in ((28,955),(56,955),(28,983)):
            doc=json.loads((root/f"reports/task208-run/constructed-H{h}-o{o}.json").read_text())
            for cat in fe.MEMBERS:
                rows=[p for p in doc["points"] if p["model"]==ml.MODEL and p["category"]==cat]
                fit=[x for x in receipts if x["fold_id"]==sp.Fold(h,"test",o,cat).fold_id and x["model"]==ml.MODEL]
                it.require(len(fit)==1 and fit[0]["ml_success"] and fit[0]["history_max_index"]==o and
                    pd.Timestamp(fit[0]["training"]["training_date_max"])==sp.index_day(o), "Final path fit-cutoff conflict")
                add(h,o,cat,rows,"TASK208_PERSISTED_BEFORE_TEST_LABELS")
        it.require(len(catalog)==66, "Served catalog incomplete")
        cal=json.loads((root/"reports/task207-closure/intervals-chronological.json").read_text())
        it.require(cal["recipe_sha256"]==recipe["recipe_sha256"], "Calibration model conflict")
        signatures={p:fingerprint(root/p) for p in manifest["input_hashes"]}
        signatures[MANIFEST]=fingerprint(root/MANIFEST)
        return cls(catalog, cal["calibration_residuals"], manifest, root=root, signatures=signatures)

    def check_ready(self):
        try:
            changed=self.root is not None and any(fingerprint(self.root/p)!=s for p,s in self.signatures.items())
        except OSError:
            changed=True
        if changed:
            raise APIError(503,"SOURCE_INTEGRITY_CHANGED","Serving inputs changed; verified restart is required")

    def info(self):
        self.check_ready()
        return dict(service_version=VERSION, data_version=self.metadata["data_version"],
            generator_version=self.metadata["generator_version"], selected_model=ml.MODEL,
            module_domain_mapping_version=fe.MAPPING_VERSION, published_domain_source=fe.DOMAIN_SOURCE,
            module_domain_mapping=fe.DOMAINS,
            snapshots=[dict(protocol=f"H{h}",as_of=sp.index_day(o).date().isoformat(),published_domain=c,
                supported_days=h,model_version=v["model_version"],training_cutoff=sp.index_day(o).date().isoformat())
                for (h,o,c),v in sorted(self.catalog.items())],
            serving="IMMUTABLE_SAVED_FORECASTS_NO_REQUEST_TIME_FIT_OR_PREDICT", scope="LOCAL_SYNTHETIC_INTERNAL_ONLY")

    def band(self, point, h, o, cat, unit, position):
        scope=f"H{h}:{cat}:{unit}:{position}"
        # Inspect only scope/window metadata BEFORE reading any residual error.
        entries=self.calibration.get(scope,[])
        mature=[r for r in entries if r["origin"] in sp.PROTOCOLS[h].calibration
            and r["origin"]+h<=o and r["max_label_index"]==r["origin"]+h<sp.TEST_START]
        errors=[r["error"] for r in mature]
        raw=it.interval(float(point),errors) if len(errors)>=2 else unavailable(float(point),len(errors))
        method=it.POLICY["method"] if raw["status"]!="UNAVAILABLE" else None
        return dict(lower=raw["lower"],upper=raw["upper"],interval_status=raw["status"],
            interval_level=raw["interval_level"],interval_method=method,
            calibration_evidence=dict(n_raw=len(errors),candidate_origin_blocks=len(errors),
                n_effective=raw["n_effective"],n_effective_reason=raw.get("dependence",{}).get("reason","INSUFFICIENT_K"),
                represented_course_count=len(fe.MEMBERS[cat]),aggregate_scope=scope,
                calibration_max_label=max((r["max_label_index"] for r in mature),default=None),
                calibration_origins=[r["origin"] for r in mature],reason_codes=raw["reasons"],
                recipe_sha256=self.metadata["recipe_sha256"],model_recipe_sha256=self.metadata["model_recipe_sha256"],
                data_version=self.metadata["data_version"],coverage_ci_status=CI,independence="NOT_ESTABLISHED"))

    def forecast(self, request):
        self.check_ready()
        cat=request.grouping.code
        if request.grouping.level!="published_domain" or cat not in fe.MEMBERS:
            raise APIError(422,"UNSUPPORTED_GROUPING","Only published domains STEM and Social Sciences have approved point models")
        n=request.horizon_days;h=28 if n<=28 else 56;o=origin_index(request.as_of)
        snapshot=self.catalog.get((h,o,cat))
        if snapshot is None or o<sp.PROTOCOLS[h].freeze or snapshot["training_cutoff"]!=o:
            raise APIError(409,"INSUFFICIENT_POINT_HISTORY","No eligible exact-as-of model snapshot for requested protocol")
        versions={"model":snapshot["model_version"],"data":self.metadata["data_version"],"mapping":fe.MAPPING_VERSION}
        for name in versions:
            expected=getattr(request,f"expected_{name}_version")
            if expected is not None and expected!=versions[name]:
                raise APIError(409,"VERSION_MISMATCH","Expected version does not match the eligible artifact",dict(version_type=name))
        predictions=[]
        for d,point in enumerate(snapshot["points"][:n],1):
            predictions.append(dict(date=sp.index_day(o+d).date().isoformat(),horizon_day=d,point=point,
                **self.band(point,h,o,cat,"daily",d)))
        status=max((p["interval_status"] for p in predictions),key=RANK.__getitem__)
        if request.interval_mode=="require_calibrated" and status!="CALIBRATED":
            raise APIError(409,"INSUFFICIENT_CALIBRATION","Every requested daily interval must meet A025 in strict mode",
                dict(interval_status=status,coverage_ci_status=CI,
                     unsupported_days=[p["horizon_day"] for p in predictions if p["interval_status"]!="CALIBRATED"]))
        weekly=[]
        for start in range(0,n,7):
            rows=predictions[start:start+7];point=sum(p["point"] for p in rows);partial=len(rows)<7
            band=(dict(lower=None,upper=None,interval_status="UNAVAILABLE",interval_level=None,interval_method=None,
                calibration_evidence=dict(reason_codes=["PARTIAL_WEEK_UNSUPPORTED"],coverage_ci_status=CI)) if partial
                else self.band(point,h,o,cat,"week",start//7+1))
            weekly.append(dict(start_date=rows[0]["date"],end_date=rows[-1]["date"],covered_days=len(rows),
                partial=partial,point_sum=point,**band))
        warnings=["SYNTHETIC_SCENARIO_NOT_OBSERVED_DEMAND","INSUFFICIENT_TEST_BLOCKS_NO_NOMINAL_COVERAGE_GUARANTEE"]
        if any(p["interval_status"]=="EXPLORATORY" for p in predictions):warnings.append("EXPLORATORY_NOT_CALIBRATED")
        if any(p["interval_status"]=="UNAVAILABLE" for p in predictions):warnings.append("INTERVAL_UNAVAILABLE")
        if any(p["partial"] for p in weekly):warnings.append("PARTIAL_WEEK_POINT_SUM_ONLY")
        return deepcopy(dict(scenario_id=request.scenario_id,grouping=request.grouping.model_dump(),
            as_of=fe.end_of_day(sp.index_day(o)).isoformat(),horizon_days=n,protocol=f"H{h}",
            model_version=versions["model"],model_recipe_sha256=self.metadata["model_recipe_sha256"],data_version=versions["data"],
            generator_version=self.metadata["generator_version"],module_domain_mapping_version=versions["mapping"],
            training_cutoff=sp.index_day(snapshot["training_cutoff"]).date().isoformat(),
            time_basis="SYNTHETIC_CALENDAR_UTC_END_OF_DAY",units="registrations/category/day",
            weekly_units="registrations/category/covered_window",provenance=dict(target="SYNTHETIC",
                forecast="DERIVED_FROM_SYNTHETIC_HISTORY",calendar="ASSUMED",interval_target="ASSUMED",
                published_domain_source=fe.DOMAIN_SOURCE,published_domain_members=list(fe.MEMBERS[cat]),
                served_from=snapshot["source"],selection="FROZEN_H28_TUNING_ONLY"),
            interval_status=status,interval_level=.9 if status=="CALIBRATED" else None,interval_target_level=.9,
            interval_method=it.POLICY["method"] if status!="UNAVAILABLE" else None,
            calibration_evidence=dict(scope_type="aggregate_series",model_version=versions["model"],
                represented_course_count=len(fe.MEMBERS[cat]),coverage_ci_status=CI,
                per_day_evidence="predictions[].calibration_evidence",test_origin_blocks=2 if h==28 else 1),
            warnings=warnings,predictions=predictions,weekly_predictions=weekly))


def create_app(store=None, root=ROOT):
    @asynccontextmanager
    async def lifespan(app):
        try:
            app.state.store=store if store is not None else ForecastStore.from_root(root)
            app.state.store.check_ready()
        except Exception:
            app.state.store=None
        yield
    app=FastAPI(title="Synthetic Enrollment Forecast API",version=VERSION,lifespan=lifespan)
    @app.middleware("http")
    async def request_id(request,call_next):
        supplied=request.headers.get("X-Request-ID","")
        request.state.request_id=supplied if re.fullmatch(r"[A-Za-z0-9._-]{1,64}",supplied) else uuid.uuid4().hex
        response=await call_next(request)
        response.headers["X-Request-ID"]=request.state.request_id
        return response
    def error(request,status,code,message,details=None):
        return JSONResponse(status_code=status,content=dict(error_code=code,message=message,
            request_id=request.state.request_id,provenance="LOCAL_SYNTHETIC_INTERNAL_ONLY",details=details or {}))
    @app.exception_handler(APIError)
    async def api_error(request,exc):
        return error(request,exc.status,exc.code,exc.message,exc.details)
    @app.exception_handler(RequestValidationError)
    async def invalid(request,exc):
        return error(request,422,"INVALID_REQUEST","Request does not satisfy the forecast contract",
            dict(issues=[dict(location=list(e["loc"]),type=e["type"]) for e in exc.errors()]))
    @app.exception_handler(StarletteHTTPException)
    async def http_error(request,exc):
        code={404:"NOT_FOUND",405:"METHOD_NOT_ALLOWED"}.get(exc.status_code,"HTTP_ERROR")
        return error(request,exc.status_code,code,"Requested operation is unavailable")
    def ready():
        service=getattr(app.state,"store",None)
        if service is None:raise APIError(503,"MODEL_UNAVAILABLE","Verified model artifacts are unavailable")
        service.check_ready()
        return service
    @app.get("/health/live")
    def live():return dict(status="LIVE",scope="LOCAL_ONLY")
    @app.get("/health/ready")
    def health():
        ready();return dict(status="READY",service_version=VERSION)
    @app.get("/metadata")
    def metadata():return ready().info()
    @app.post("/forecast")
    def forecast(body:ForecastRequest,request:Request):
        try:
            result=ready().forecast(body)
        except APIError:
            raise
        except Exception:
            raise APIError(503,"MODEL_UNAVAILABLE","Forecast contract could not be safely fulfilled") from None
        result["request_id"]=request.state.request_id
        return result
    return app


app=create_app()
