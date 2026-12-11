"""TASK303 closure: representative public checks only; no browser/auth/fitting."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import time
from urllib.parse import quote
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import httpx

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
STAGE=ROOT/'build/task303-release-v2'
API='https://ba-enrollment-api.onrender.com'
UI='https://ba-edtech-5vyfjyfyujf5uexzc2jfya.streamlit.app'
REPO='Luf123B57t/BA-Edtech'
BRANCH='task303-release-v2'
PIN='ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e'
assert not (OUT/'public-recheck.json').exists(), 'Preserve historical receipts; use a new evidence directory'
cases=[];raw=[];first_observation=None;github={};warm=[];fatal=None
started=datetime.now(timezone.utc).isoformat()

def check(name,ok,details=None):
    cases.append(dict(name=name,status='PASS' if ok else 'FAIL',details=details))
    print(('PASS ' if ok else 'FAIL ')+name,flush=True)

def request(client,method,url,**kw):
    began=datetime.now(timezone.utc).isoformat();t=time.perf_counter()
    try:
        r=client.request(method,url,**kw)
        elapsed=time.perf_counter()-t
        row=dict(started_utc=began,method=method,url=url,status_code=r.status_code,
                 seconds=elapsed,bytes=len(r.content),body_sha256=hashlib.sha256(r.content).hexdigest(),
                 content_type=r.headers.get('content-type'))
        if url.startswith(API):
            row['request']=kw.get('json')
            try:row['response']=r.json()
            except ValueError:row['body_preview']=r.text[:150]
        raw.append(row)
        return r,elapsed
    except httpx.HTTPError as exc:
        raw.append(dict(started_utc=began,method=method,url=url,seconds=time.perf_counter()-t,error=f'{type(exc).__name__}: {exc}'))
        raise

try:
    with httpx.Client(timeout=85,trust_env=False,follow_redirects=False) as client:
        # First real service request precedes GitHub checks; no synthetic warm-up/keepalive.
        ready,seconds=request(client,'GET',API+'/health/ready')
        first_observation=dict(seconds=seconds,status_code=ready.status_code,
                               classification='FIRST_OBSERVED_REQUEST; cold/warm process state not proven without provider logs',
                               started_utc=raw[0]['started_utc'])
        print('FIRST_REQUEST',json.dumps(first_observation),flush=True)
        check('current_readiness',ready.status_code==200 and ready.json().get('status')=='READY')
        with ZipFile(STAGE/'data/responses.zip') as archive:
            expected_metadata=json.loads(archive.read('metadata.json'))
            meta,_=request(client,'GET',API+'/metadata')
            check('current_metadata_frozen_parity',meta.status_code==200 and meta.json()==expected_metadata)
            for route in ('/health/live','/docs'):
                r,_=request(client,'GET',API+route)
                check('current_'+route,r.status_code==200)
            for cat in ('STEM','Social Sciences'):
                for n in (1,7,8,28,29,35,56):
                    body=dict(grouping=dict(level='published_domain',code=cat),as_of='2026-08-13',horizon_days=n)
                    r,_=request(client,'POST',API+'/forecast',json=body)
                    result=r.json();result.pop('request_id',None)
                    expected=json.loads(archive.read(f'H{28 if n<=28 else 56}/955/{cat}/{n}.json'))
                    check(f'current_frozen_parity:{cat}:N{n}',r.status_code==200 and result==expected)
            original=dict(grouping=dict(level='published_domain',code='STEM'),as_of='2026-08-13',horizon_days=28)
            unavailable=dict(grouping=dict(level='published_domain',code='Social Sciences'),as_of='2025-03-25',horizon_days=8)
            r,_=request(client,'POST',API+'/forecast',json=unavailable)
            body=r.json()
            check('current_unavailable_no_fabricated_bounds',r.status_code==200 and body['interval_status']=='UNAVAILABLE' and all(p['lower'] is None and p['upper'] is None for p in body['predictions']))
            errors=[('strict409',{**original,'interval_mode':'require_calibrated'},409,'INSUFFICIENT_CALIBRATION'),
                    ('invalid_horizon422',{**original,'horizon_days':57},422,'INVALID_REQUEST'),
                    ('ineligible_asof409',{**original,'as_of':'2026-08-14'},409,'INSUFFICIENT_POINT_HISTORY'),
                    ('data_version409',{**original,'expected_data_version':'wrong'},409,'VERSION_MISMATCH')]
            for name,body,status,code in errors:
                r,_=request(client,'POST',API+'/forecast',json=body)
                check('current_'+name,r.status_code==status and r.json().get('error_code')==code)
            previous=None
            for i in range(5):
                r,seconds=request(client,'POST',API+'/forecast',json=original,headers={'X-Request-ID':'task303-closure-fixed'})
                warm.append(seconds)
                check(f'current_deterministic_warm_{i+1}',r.status_code==200 and (previous is None or r.content==previous))
                previous=r.content
        # Do not query/render a provider account or follow an authentication redirect.
        front,_=request(client,'GET',UI+'/')
        ui=dict(url=UI,http_status=front.status_code,agent_browser='NOT_RUN; owner elected manual browser evidence',
                login_attempts=0,redirect_followed=False)
        (OUT/'dashboard-frontdoor.json').write_text(json.dumps(ui,indent=2)+'\n')
        repo_response,_=request(client,'GET',f'https://api.github.com/repos/{REPO}')
        repo=repo_response.json()
        check('current_github_public',repo_response.status_code==200 and repo.get('private') is False)
        branch_response,_=request(client,'GET',f'https://api.github.com/repos/{REPO}/branches/{BRANCH}')
        commit=branch_response.json()['commit']['sha']
        tree_response,_=request(client,'GET',f'https://api.github.com/repos/{REPO}/git/trees/{commit}?recursive=1')
        tree=tree_response.json()
        local={p.relative_to(STAGE).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in STAGE.rglob('*') if p.is_file()}
        check('current_local_release_pin',local['release-manifest.json']==PIN)
        check('current_exact15_remote_files',not tree.get('truncated') and sorted(local)==sorted(x['path'] for x in tree['tree'] if x['type']=='blob') and len(local)==15)
        files=[]
        for name,pin in sorted(local.items()):
            r,_=request(client,'GET',f'https://raw.githubusercontent.com/{REPO}/{commit}/{quote(name,safe="/")}')
            sha=hashlib.sha256(r.content).hexdigest()
            ok=r.status_code==200 and sha==pin
            check('current_remote_sha256:'+name,ok)
            files.append(dict(path=name,expected_sha256=pin,actual_sha256=sha,status='MATCH' if ok else 'MISMATCH'))
        github=dict(repository=f'https://github.com/{REPO}',branch=BRANCH,commit_sha=commit,manifest_sha256=PIN,files=files)
except Exception as exc:
    fatal=f'{type(exc).__name__}: {exc}'
    check('public_recheck_runner_completed',False,dict(error=fatal))
finally:
    failed=[x for x in cases if x['status']=='FAIL']
    result=dict(status='PASS' if not failed else 'FAIL',started_utc=started,finished_utc=datetime.now(timezone.utc).isoformat(),
                checks=len(cases),passed=len(cases)-len(failed),failed=len(failed),http_requests=len(raw),
                first_request=first_observation,warm_forecast_seconds=warm,github=github,cases=cases,fatal_error=fatal,
                prior153checks='INHERITED PASS; representative availability/parity recheck only, not full153 rerun',
                cloud_mutations=0,browser_launches=0,scientific_execution=False,
                outstanding=['Owner-executed browser screenshots/scenarios','Provider plan/quota/billing evidence','Cold-start/restart observation with provider logs where feasible'])
    (OUT/'public-recheck.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    with (OUT/'http-receipts.jsonl').open('w') as stream:
        for row in raw:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
    suite=ET.Element('testsuite',name='TASK303.closure_public_recheck',tests=str(len(cases)),failures=str(len(failed)),errors='0',timestamp=started)
    for row in cases:
        test=ET.SubElement(suite,'testcase',classname='TASK303.Closure',name=row['name'])
        if row['status']=='FAIL':ET.SubElement(test,'failure',message='Observed failure').text=json.dumps(row['details'])
    ET.ElementTree(suite).write(OUT/'public-recheck-junit.xml',encoding='utf-8',xml_declaration=True)
    (OUT/'public-recheck-exit-code.txt').write_text('1\n' if failed else '0\n')
    print(json.dumps({k:result[k] for k in ('status','checks','passed','failed','http_requests','fatal_error')}),flush=True)
raise SystemExit(1 if failed else 0)
