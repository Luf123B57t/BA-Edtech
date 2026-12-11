"""Read-only frozen API response view. No scientific/model dependencies or I/O."""
from __future__ import annotations
from contextlib import asynccontextmanager
from copy import deepcopy
from datetime import date, timedelta
import json
import os
from pathlib import Path
import re
import uuid
from zipfile import ZipFile

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator
from starlette.exceptions import HTTPException
from typing import Literal

from deploy.task303 import release

VERSION = 'TASK301-local-artifact-v1'  # Original API contract/version, not new model.
DOMAINS = ('STEM', 'Social Sciences')
ANCHOR = date(2024, 1, 1)


def origin(value):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}T23:59:59\.999999(?:\d{1,3})?(?:Z|\+00:00)', value):
            raise ValueError('Use ISO date or UTC end-of-day timestamp')
    return (date.fromisoformat(value[:10]) - ANCHOR).days


class Grouping(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    level: str = Field(max_length=32)
    code: str = Field(min_length=1, max_length=64)


class ForecastRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    scenario_id: Literal['SIM_42_MAIN'] = 'SIM_42_MAIN'
    grouping: Grouping
    as_of: str
    horizon_days: StrictInt = Field(default=28, ge=1, le=56)
    interval_mode: Literal['prefer_calibrated', 'require_calibrated'] = 'prefer_calibrated'
    expected_model_version: str | None = Field(default=None, max_length=200)
    expected_data_version: str | None = Field(default=None, max_length=200)
    expected_mapping_version: str | None = Field(default=None, max_length=200)

    @field_validator('as_of')
    @classmethod
    def valid_asof(cls, value):
        origin(value); return value


class APIError(Exception):
    def __init__(self, status, code, message, details=None):
        self.status, self.code, self.message, self.details = status, code, message, details or {}


class Store:
    def __init__(self, root, expected=None):
        self.root = Path(root)
        self.manifest = release.verify(self.root, expected)
        self.signatures = release.fingerprints(self.root, self.manifest)
        with ZipFile(self.root / 'data/responses.zip') as archive:
            self.metadata = json.loads(archive.read('metadata.json'))
            self.keys = set(archive.namelist())
            expected_keys = {'metadata.json'}
            for row in self.metadata['snapshots']:
                h = row['supported_days']; o = origin(row['as_of']); cat = row['published_domain']
                expected_keys.update(f'H{h}/{o}/{cat}/{n}.json' for n in range(1 if h == 28 else 29, h + 1))
            if len(self.metadata['snapshots']) != 66 or self.keys != expected_keys:
                raise ValueError('RESPONSE_VIEW_INCOMPLETE')

    def ready(self):
        try:
            if release.fingerprints(self.root, self.manifest) == self.signatures:
                return
        except OSError:
            pass
        raise APIError(503, 'SOURCE_INTEGRITY_CHANGED', 'Serving inputs changed; verified restart is required')

    def forecast(self, body):
        self.ready(); cat = body.grouping.code
        if body.grouping.level != 'published_domain' or cat not in DOMAINS:
            raise APIError(422, 'UNSUPPORTED_GROUPING', 'Only published domains STEM and Social Sciences have approved point models')
        n = body.horizon_days; h = 28 if n <= 28 else 56; o = origin(body.as_of)
        name = f'H{h}/{o}/{cat}/{n}.json'
        if name not in self.keys:
            raise APIError(409, 'INSUFFICIENT_POINT_HISTORY', 'No eligible exact-as-of model snapshot for requested protocol')
        with ZipFile(self.root / 'data/responses.zip') as archive:
            response = json.loads(archive.read(name))
        for k in ('model', 'data', 'mapping'):
            actual = response['module_domain_mapping_version' if k == 'mapping' else f'{k}_version']
            expected = getattr(body, f'expected_{k}_version')
            if expected is not None and expected != actual:
                raise APIError(409, 'VERSION_MISMATCH', 'Expected version does not match the eligible artifact', dict(version_type=k))
        if body.interval_mode == 'require_calibrated':
            raise APIError(409, 'INSUFFICIENT_CALIBRATION', 'Every requested daily interval must meet A025 in strict mode',
                dict(interval_status=response['interval_status'], coverage_ci_status='NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS',
                    unsupported_days=[p['horizon_day'] for p in response['predictions'] if p['interval_status'] != 'CALIBRATED']))
        return response


def create_app(root=None, expected=None):
    root = Path(root or os.environ.get('TASK303_ARTIFACT_ROOT', release.ROOT))
    @asynccontextmanager
    async def lifespan(app):
        try: app.state.store = Store(root, expected)
        except Exception: app.state.store = None
        yield
        app.state.store = None
    app = FastAPI(title='Synthetic Enrollment Forecast API', version=VERSION, lifespan=lifespan)
    @app.middleware('http')
    async def request_id(request, call_next):
        supplied = request.headers.get('X-Request-ID', '')
        request.state.request_id = supplied if re.fullmatch(r'[A-Za-z0-9._-]{1,64}', supplied) else uuid.uuid4().hex
        response = await call_next(request); response.headers['X-Request-ID'] = request.state.request_id
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Cache-Control'] = 'no-store'
        return response
    def error(request, status, code, message, details=None):
        return JSONResponse(status_code=status, content=dict(error_code=code, message=message,
            request_id=request.state.request_id, provenance='LOCAL_SYNTHETIC_INTERNAL_ONLY', details=details or {}))
    @app.exception_handler(APIError)
    async def api_error(request, exc):
        return error(request, exc.status, exc.code, exc.message, exc.details)
    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return error(request, 422, 'INVALID_REQUEST', 'Request does not satisfy the forecast contract',
            dict(issues=[dict(location=list(e['loc']), type=e['type']) for e in exc.errors()]))
    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        return error(request, exc.status_code, {404:'NOT_FOUND',405:'METHOD_NOT_ALLOWED'}.get(exc.status_code,'HTTP_ERROR'),
                     'Requested operation is unavailable')
    def ready():
        store = getattr(app.state, 'store', None)
        if store is None: raise APIError(503, 'MODEL_UNAVAILABLE', 'Verified model artifacts are unavailable')
        store.ready(); return store
    @app.get('/health/live')
    def live(): return dict(status='LIVE', scope='LOCAL_ONLY')  # Preserved provenance contract.
    @app.get('/health/ready')
    def health(): ready(); return dict(status='READY', service_version=VERSION)
    @app.get('/metadata')
    def metadata(): return deepcopy(ready().metadata)
    @app.post('/forecast')
    def forecast(body: ForecastRequest, request: Request):
        try: response = ready().forecast(body)
        except APIError: raise
        except Exception: raise APIError(503, 'MODEL_UNAVAILABLE', 'Forecast contract could not be safely fulfilled') from None
        response['request_id'] = request.state.request_id; return response
    return app


app = create_app()
