"""TASK303 release parity/security tests. No training, scoring or cloud calls."""
from copy import deepcopy
from datetime import date, timedelta
import importlib.metadata as md
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

import httpx
from fastapi.testclient import TestClient
from packaging.requirements import Requirement
from packaging.version import Version
import pyarrow.parquet as pq
import pytest
import yaml
from streamlit.testing.v1 import AppTest

from app import dashboard as core
from deploy.task303 import api, dashboard as ui, release

ROOT=Path(__file__).resolve().parents[1]
STAGE=ROOT/'build/task303-release'
PIN=release.sha256(STAGE/release.MANIFEST)
MANIFEST=json.loads((STAGE/release.MANIFEST).read_text())
with ZipFile(STAGE/'data/responses.zip') as z:
    META=json.loads(z.read('metadata.json'))
SNAPSHOTS=META['snapshots']


@pytest.fixture(scope='session')
def client():
    with TestClient(api.create_app(STAGE,PIN)) as c: yield c


@pytest.fixture(scope='session')
def original(research_root):
    from src.api.app import ForecastStore
    return ForecastStore.from_root(research_root)


def body(s,n=None,**kwargs):
    return dict(grouping=dict(level='published_domain',code=s['published_domain']),as_of=s['as_of'],
                horizon_days=n or s['supported_days'],**kwargs)


def response(client,cat='STEM',o=955,n=28):
    return client.post('/forecast',json=dict(grouping=dict(level='published_domain',code=cat),
        as_of=(date(2024,1,1)+timedelta(days=o)).isoformat(),horizon_days=n))


@pytest.mark.parametrize('snapshot',SNAPSHOTS,ids=lambda s:f"{s['protocol']}-{s['as_of']}-{s['published_domain']}")
def test_every_served_prefix_exact_original_response(client,original,snapshot,monkeypatch):
    """66 scientific paths x28 valid N =1848 exact API payload comparisons."""
    from src.api.app import ForecastRequest
    h=snapshot['supported_days']
    for n in range(1 if h==28 else 29,h+1):
        request=core.request_body(META,snapshot,n)
        got=client.post('/forecast',json=request,headers={'X-Request-ID':'release-parity'})
        assert got.status_code==200
        output=got.json(); assert output.pop('request_id')=='release-parity'
        assert output==original.forecast(ForecastRequest(**request))
        core.validate_forecast(output,request,META)
        assert len(output['predictions'])==n
        assert output['interval_status'] in ('EXPLORATORY','UNAVAILABLE')
        for row in output['predictions']:
            evidence=row['calibration_evidence']
            assert evidence['calibration_max_label'] is None or evidence['calibration_max_label']<=api.origin(snapshot['as_of'])
        assert all(w['point_sum']==sum(p['point'] for p in output['predictions'][i*7:i*7+7]) for i,w in enumerate(output['weekly_predictions']))
    monkeypatch.setenv('TASK303_RELEASE_SHA256',PIN)
    history=ui.history(STAGE,output)
    assert history.time_index.max()==api.origin(snapshot['as_of']) and len(history)==90
    assert history.attrs['source_data_version']==output['data_version']
    assert history.attrs['sha256']!=output['data_version']  # Projection hash isn't original version.
    daily,weekly=core.plot_frames(history,output)
    assert history.date.max()<daily.date.min()


def test_metadata_health_restart_and_determinism(client):
    assert client.get('/health/ready').json()==dict(status='READY',service_version=api.VERSION)
    assert client.get('/health/live').status_code==200
    assert client.get('/metadata').json()==META
    core.validate_metadata(META)
    assert len(META['snapshots'])==66
    r=body(SNAPSHOTS[-1]);headers={'X-Request-ID':'stable-id'}
    first=client.post('/forecast',json=r,headers=headers)
    with TestClient(api.create_app(STAGE,PIN)) as restarted:
        assert restarted.post('/forecast',json=r,headers=headers).content==first.content
    assert first.headers['cache-control']=='no-store'
    assert 'access-control-allow-origin' not in first.headers


@pytest.mark.parametrize('n',[0,57,True,28.0,'28',None])
def test_invalid_horizon(client,n):
    r=body(SNAPSHOTS[-1]);r['horizon_days']=n
    out=client.post('/forecast',json=r)
    assert out.status_code==422 and out.json()['error_code']=='INVALID_REQUEST'


@pytest.mark.parametrize('cat',['CCC','ALL_DOMAINS','stem','Social Science'])
def test_no_module_or_arbitrary_group(client,cat):
    assert response(client,cat=cat).status_code==422


@pytest.mark.parametrize('field',['model','data','mapping'])
def test_expected_version_mismatch(client,field):
    out=client.post('/forecast',json=body(SNAPSHOTS[-1],**{f'expected_{field}_version':'invalid'}))
    assert out.status_code==409 and out.json()['error_code']=='VERSION_MISMATCH'


@pytest.mark.parametrize('asof',['2026-08-14','2024-01-01','2026-12-31','2026-08-13T00:00:00Z','invalid','2026-02-30'])
def test_asof_guards(client,asof):
    r=body(SNAPSHOTS[-1]);r['as_of']=asof
    assert client.post('/forecast',json=r).status_code in (409,422)


@pytest.mark.parametrize('suffix',['','T23:59:59.999999Z','T23:59:59.999999999+00:00'])
def test_utc_equivalence(client,suffix):
    s=next(s for s in SNAPSHOTS if s['protocol']=='H28' and s['as_of']=='2026-08-13' and s['published_domain']=='STEM')
    r=body(s,28);r['as_of']+=suffix
    assert client.post('/forecast',json=r).status_code==200


@pytest.mark.parametrize('o,n,state',[(449,28,'UNAVAILABLE'),(477,8,'UNAVAILABLE'),(955,28,'EXPLORATORY'),(955,56,'EXPLORATORY')])
def test_actual_intervals_default_and_strict(client,o,n,state):
    b=response(client,o=o,n=n).json();assert b['interval_status']==state
    if state=='UNAVAILABLE':assert all(p['lower'] is None and p['upper'] is None for p in b['predictions'])
    r=body(next(s for s in SNAPSHOTS if s['as_of']==b['training_cutoff'] and s['published_domain']=='STEM' and s['supported_days']==(28 if n<=28 else 56)),n,interval_mode='require_calibrated')
    strict=client.post('/forecast',json=r)
    assert strict.status_code==409 and strict.json()['error_code']=='INSUFFICIENT_CALIBRATION'
    assert strict.json()['details']['unsupported_days']==list(range(1,n+1))


@pytest.mark.parametrize('file',['data/responses.zip','data/history.parquet','deploy/task303/api.py','release-manifest.json'])
@pytest.mark.parametrize('action',['remove','corrupt'])
def test_fail_closed_missing_corrupt_changed(tmp_path,file,action):
    dest=tmp_path/'release';shutil.copytree(STAGE,dest)
    with TestClient(api.create_app(dest,PIN)) as running:
        assert running.get('/health/ready').status_code==200
        p=dest/file
        if action=='remove':p.unlink()
        else:p.write_bytes(p.read_bytes()+b'broken')
        assert running.get('/health/ready').status_code==503
        assert response(running).status_code==503
        with TestClient(api.create_app(dest,PIN)) as restarted:
            assert restarted.get('/health/live').status_code==200
            assert restarted.get('/metadata').status_code==503


@pytest.mark.parametrize('url',[
 'http://ba-enrollment-api.onrender.com','https://other.onrender.com',
 'https://ba-enrollment-api.onrender.com.evil.example','https://user:password@ba-enrollment-api.onrender.com',
 'https://ba-enrollment-api.onrender.com/path','https://ba-enrollment-api.onrender.com?x=1',
 'https://127.0.0.1','https://169.254.169.254','http://localhost:8000','https://ba-enrollment-api.onrender.com:444'])
def test_cloud_ssrf_block(url):
    with pytest.raises((core.DashboardError,ValueError)):ui.api_url(url,['https://ba-enrollment-api.onrender.com'])


def test_allowed_origins_and_no_redirects():
    assert ui.api_url('https://ba-enrollment-api.onrender.com/',['https://ba-enrollment-api.onrender.com'])=='https://ba-enrollment-api.onrender.com'
    assert ui.api_url('http://127.0.0.1:8000',[],local=True)=='http://127.0.0.1:8000'
    with httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(302,headers={'location':'http://169.254.169.254'},json={})),follow_redirects=False) as c:
        with pytest.raises(core.DashboardError):core.api_json(c,'GET','https://ba-enrollment-api.onrender.com/metadata')


@pytest.mark.parametrize('status',[409,422,503])
def test_error_contract(client,status):
    if status==409:r=client.post('/forecast',json=body(SNAPSHOTS[-1],expected_data_version='bad'))
    elif status==422:r=response(client,n=57)
    else:
        with TestClient(api.create_app(STAGE,'0'*64)) as c:r=c.get('/health/ready')
    assert r.status_code==status
    assert set(r.json())=={'error_code','message','request_id','provenance','details'}
    assert '/Users/' not in r.text and 'Traceback' not in r.text


def test_history_predicate_before_target_io(client,monkeypatch):
    monkeypatch.setenv('TASK303_RELEASE_SHA256',PIN)
    b=response(client,cat='Social Sciences',o=955,n=56).json();real=pq.read_table;calls=[]
    def bounded(path,*args,**kwargs):
        assert kwargs['columns']==MANIFEST['historical_projection']['columns']
        assert ('time_index','<=',955) in kwargs['filters'] and ('published_domain','=','Social Sciences') in kwargs['filters']
        calls.append(kwargs);return real(path,*args,**kwargs)
    monkeypatch.setattr(pq,'read_table',bounded)
    history=ui.history(STAGE,b)
    assert len(calls)==1 and history.time_index.max()==955
    monkeypatch.setenv('TASK303_RELEASE_SHA256','0'*64)
    with pytest.raises(ValueError):ui.history(STAGE,b)
    assert len(calls)==1


def test_release_completeness_schema_security_and_sources():
    doc=release.verify(STAGE,PIN)
    assert all(release.sha256(ROOT/p)==h for p,h in doc['source_hashes'].items())
    assert doc['response_variants']==1848 and doc['scientific_paths']==66
    table=pq.read_table(STAGE/'data/history.parquet')
    assert table.column_names==MANIFEST['historical_projection']['columns'] and table.num_rows==1248
    assert table['time_index'].to_pylist()==list(range(360,984))*2
    assert {p.relative_to(STAGE).as_posix() for p in STAGE.rglob('*') if p.is_file()}=={release.MANIFEST,*(x['path'] for x in doc['files'])}
    forbidden=['id_student','studentVle','studentInfo','test_fixture','CALIBRATED_TEST_FIXTURE']
    with ZipFile(STAGE/'data/responses.zip') as z:
        for p in z.namelist():
            s=z.read(p).decode()
            assert all(key not in s for key in forbidden)
            if p!='metadata.json':assert json.loads(s)['interval_status']!='CALIBRATED'
    assert not any(p in x['path'].lower() for x in doc['files'] for p in ('secret','.env','archive/','reports/','tests/','.venv'))


def test_runtime_dependency_compatibility_and_native_config():
    for name in ('requirements-api.lock','requirements.txt'):
        for line in (ROOT/'deploy/task303'/name).read_text().splitlines():
            if not line or line.startswith('#'):continue
            req=Requirement(line)
            if req.marker and not req.marker.evaluate():continue
            assert Version(md.version(req.name)) in req.specifier
    config=yaml.safe_load((STAGE/'render.yaml').read_text())
    service=config['services'][0]
    assert len(config['services'])==1 and service['plan']=='free' and service['runtime']=='python'
    assert service['autoDeployTrigger']=='off' and service['healthCheckPath']=='/health/ready'
    assert not (STAGE/'Dockerfile').exists()


def test_api_runtime_has_no_scientific_import_or_model_execution():
    command=[sys.executable,'-c',"import sys;from deploy.task303.api import Store;s=Store(sys.argv[1],sys.argv[2]);assert not any(k in sys.modules for k in ('sklearn','pandas','numpy','pyarrow'));print('NO_SCIENTIFIC_IMPORT_PASS')",str(STAGE),PIN]
    run=subprocess.run(command,cwd=STAGE,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True)
    assert run.returncode==0,run.stderr
    assert 'NO_SCIENTIFIC_IMPORT_PASS' in run.stdout


def dashboard_script():
    import os
    from pathlib import Path
    from deploy.task303 import dashboard as ui
    from deploy.task303 import api
    from fastapi.testclient import TestClient
    ui.ROOT=Path(os.environ['TASK303_TEST_STAGE'])
    with TestClient(api.create_app(ui.ROOT,os.environ['TASK303_RELEASE_SHA256'])) as c:ui.main(c)


@pytest.mark.parametrize('cat,n,o,strict,state',[
 ('STEM',28,955,False,'EXPLORATORY'),('Social Sciences',56,955,False,'EXPLORATORY'),
 ('STEM',8,449,False,'UNAVAILABLE'),('Social Sciences',28,955,True,'INSUFFICIENT_CALIBRATION')])
def test_cloud_entry_actual_render(client,monkeypatch,cat,n,o,strict,state):
    monkeypatch.setenv('TASK303_TEST_STAGE',str(STAGE));monkeypatch.setenv('TASK303_RELEASE_SHA256',PIN)
    monkeypatch.setenv('TASK303_API_URL','https://ba-enrollment-api.onrender.com')
    monkeypatch.setenv('TASK303_ALLOWED_API_ORIGINS','https://ba-enrollment-api.onrender.com')
    app=AppTest.from_function(dashboard_script,default_timeout=20)
    app.query_params.update(domain=cat,horizon=str(n),as_of=(api.ANCHOR+timedelta(days=o)).isoformat(),strict='1' if strict else '0')
    app.run();assert not app.exception
    assert any(ui.WARNING in w.value for w in app.warning)
    if strict:assert any(state in e.value for e in app.error)
    else:
        assert not app.error
        assert app.sidebar.selectbox[0].value==cat and app.sidebar.slider[0].value==n
        assert len(app.get('vega_lite_chart'))==2
        assert any('Model version:' in c.value for c in app.caption)


def test_unavailable_and_invalid_config_render(monkeypatch):
    monkeypatch.setenv('TASK303_TEST_STAGE',str(STAGE));monkeypatch.setenv('TASK303_RELEASE_SHA256','0'*64)
    app=AppTest.from_function(dashboard_script,default_timeout=20).run()
    assert not app.exception and any('RELEASE_UNAVAILABLE' in e.value for e in app.error)


def test_public_clone_release_serves_and_validates_all_packed_responses():
    release_root = ROOT.parent
    pin = "04ea0d1645624f2d8eb29dfbc39ca413cf235eab7babc2e40715f78c7fa1c133"
    manifest = release.verify(release_root, pin)
    count = 0
    with TestClient(api.create_app(release_root, pin)) as public, ZipFile(
        release_root / "data/responses.zip"
    ) as archive:
        assert public.get("/health/ready").json()["status"] == "READY"
        metadata = public.get("/metadata").json()
        for snapshot in metadata["snapshots"]:
            horizon = snapshot["supported_days"]
            for days in range(1 if horizon == 28 else 29, horizon + 1):
                request = core.request_body(metadata, snapshot, days)
                result = public.post("/forecast", json=request)
                assert result.status_code == 200
                payload = result.json()
                core.validate_forecast(payload, request, metadata)
                payload.pop("request_id")
                origin = api.origin(snapshot["as_of"])
                path = f"H{horizon}/{origin}/{snapshot['published_domain']}/{days}.json"
                assert payload == json.loads(archive.read(path))
                count += 1
    assert count == manifest["response_variants"] == 1848
