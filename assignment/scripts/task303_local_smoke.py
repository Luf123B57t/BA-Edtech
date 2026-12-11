"""TASK303 new local staged-runtime smoke; isolated browser; no cloud sessions."""
from __future__ import annotations
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlencode

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
OUT=ROOT/'reports/task303-preflight'
STAGE=ROOT/'build/task303-release'
PYTHON=ROOT/'.venv-task302/bin/python'
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','LOKY_MAX_CPU_COUNT'):
    os.environ[name]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'


def api_server(port):
    sys.path.insert(0,str(STAGE))
    import uvicorn
    started=time.perf_counter()
    try:uvicorn.run('deploy.task303.api:app',host='127.0.0.1',port=port,log_level='warning',access_log=False)
    finally:
        (OUT/'api-resource.json').write_text(json.dumps(dict(peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            platform=platform.platform(),macOS_ru_maxrss_unit='bytes',process_runtime_seconds=time.perf_counter()-started),indent=2)+'\n')


def run():
    import httpx
    from scripts.task302_browser_smoke import CDP,free_port,wait_http,get_json
    shots=OUT/'screenshots';shots.mkdir(exist_ok=False)
    pin=hashlib.sha256((STAGE/'release-manifest.json').read_bytes()).hexdigest()
    env={**os.environ,'TASK303_RELEASE_SHA256':pin,'TASK303_ARTIFACT_ROOT':str(STAGE),'PYTHONPATH':str(STAGE),
         'TASK303_LOCAL':'1','TASK303_API_TIMEOUT':'5'}
    children=[];logs=[];rss={};receipt=dict(scope='LOCAL_STAGED_RELEASE_ONLY',status='RUNNING',screenshots=[],
        original_scientific_artifacts_unchanged=True,cloud_access=False,fixture=False,started_utc=datetime.now(timezone.utc).isoformat())
    resources=dict(platform=platform.platform(),python=platform.python_version(),api_restart='NOT_RUN',
        caveat='macOS local single-user; Linux provider CPU/RAM/network/wheels/cold start NOT_VERIFIED; no production SLA',
        release_bytes=sum(p.stat().st_size for p in STAGE.rglob('*') if p.is_file()),imports={})
    scratch=Path(tempfile.mkdtemp(prefix='task303-chrome-',dir='/private/tmp'))
    def spawn(label,cmd,extra=None):
        log=(OUT/f'{label}.log').open('w');logs.append(log)
        child=subprocess.Popen(cmd,cwd=STAGE,env={**env,**(extra or {})},stdout=log,stderr=subprocess.STDOUT)
        children.append(child);receipt.setdefault('processes',[]).append(dict(label=label,pid=child.pid,command=cmd));return child
    def sample(label,child):
        if child.poll() is not None:return
        result=subprocess.run(['/bin/ps','-o','rss=','-p',str(child.pid)],text=True,capture_output=True)
        if result.returncode==0 and result.stdout.strip():rss[label]=max(rss.get(label,0),int(result.stdout.strip())*1024)
    try:
        import_cmd='import time,resource,json;t=time.perf_counter();import {module};print(json.dumps(dict(seconds=time.perf_counter()-t,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))'
        for name,module in [('API','deploy.task303.api'),('UI','deploy.task303.dashboard')]:
            result=subprocess.run([str(PYTHON),'-c',import_cmd.format(module=module)],cwd=STAGE,env=env,text=True,capture_output=True)
            assert result.returncode==0,result.stderr
            resources['imports'][name]=json.loads(result.stdout)
        api_port,ui_port,cdp_port=[free_port() for _ in range(3)]
        env['TASK303_API_URL']=f'http://127.0.0.1:{api_port}'
        start=time.perf_counter();api=spawn('api',[str(PYTHON),str(Path(__file__).resolve()),'--api',str(api_port)])
        wait_http(f'http://127.0.0.1:{api_port}/health/ready');resources['API_startup_ready_seconds']=time.perf_counter()-start
        start=time.perf_counter();ui=spawn('streamlit',[str(PYTHON),'-m','streamlit','run','deploy/task303/dashboard.py',
            '--server.address=127.0.0.1',f'--server.port={ui_port}','--server.headless=true','--browser.gatherUsageStats=false','--server.fileWatcherType=none'])
        wait_http(f'http://127.0.0.1:{ui_port}/_stcore/health');resources['UI_health_startup_seconds']=time.perf_counter()-start
        with httpx.Client(base_url=f'http://127.0.0.1:{api_port}',timeout=5,trust_env=False) as http:
            request=dict(grouping=dict(level='published_domain',code='STEM'),as_of='2026-08-13',horizon_days=28)
            baseline=http.post('/forecast',json=request,headers={'X-Request-ID':'restart'}).json()
            for cat in ('STEM','Social Sciences'):
                for n in range(1,57):
                    r=http.post('/forecast',json={**request,'grouping':dict(level='published_domain',code=cat),'horizon_days':n})
                    assert r.status_code==200 and len(r.json()['predictions'])==n
                    sample('API',api)
            receipt['TCP_valid_requests']=112
            timings=[]
            for _ in range(50):
                start=time.perf_counter();r=http.post('/forecast',json=request);assert r.status_code==200
                timings.append(time.perf_counter()-start)
            resources['warm_HTTP_50']={'median_seconds':statistics.median(timings),'p95_seconds':sorted(timings)[47],
                'max_seconds':max(timings),'concurrency':1,'cold_start_excluded':True}
            api.terminate();api.wait(timeout=10)
            api=spawn('api-restart',[str(PYTHON),str(Path(__file__).resolve()),'--api',str(api_port)])
            wait_http(f'http://127.0.0.1:{api_port}/health/ready')
            assert http.post('/forecast',json=request,headers={'X-Request-ID':'restart'}).json()==baseline
            resources['api_restart']='IDENTICAL_RESPONSE_WITH_FIXED_REQUEST_ID'
        chrome='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        assert Path(chrome).is_file(),'Existing Chrome unavailable; no install/download'
        spawn('chrome',[chrome,'--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking',
            '--disable-component-update','--disable-sync','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1',
            f'--user-data-dir={scratch/"profile"}',f'--remote-debugging-port={cdp_port}','about:blank'])
        wait_http(f'http://127.0.0.1:{cdp_port}/json/version')
        target=next(t for t in get_json(f'http://127.0.0.1:{cdp_port}/json/list') if t['type']=='page')
        browser=CDP(target['webSocketDebuggerUrl'])
        try:
            browser.send('Page.enable');browser.send('Emulation.setDeviceMetricsOverride',dict(width=1440,height=1900,deviceScaleFactor=1,mobile=False))
            cases=[('STEM-H28','STEM',28,'2026-08-13',False,'EXPLORATORY',True),
                ('Social-Sciences-H56','Social Sciences',56,'2026-08-13',False,'EXPLORATORY',True),
                ('UNAVAILABLE','Social Sciences',8,'2025-03-25',False,'UNAVAILABLE',True),
                ('strict409','STEM',28,'2026-08-13',True,'INSUFFICIENT_CALIBRATION',False),
                ('API-unavailable','STEM',28,'2026-08-13',False,'API_UNAVAILABLE',False)]
            for label,domain,n,asof,strict,expected,charts in cases:
                if label=='API-unavailable':api.terminate();api.wait(timeout=10)
                url=f'http://127.0.0.1:{ui_port}/?'+urlencode(dict(domain=domain,horizon=n,as_of=asof,strict='1' if strict else '0'))
                browser.send('Page.navigate',dict(url=url));end=time.monotonic()+45;visible=''
                while time.monotonic()<end:
                    visible=browser.value('document.body.innerText') or '';canvas=browser.value("document.querySelectorAll('canvas').length") or 0
                    sample('UI',ui);sample('API',api)
                    if expected in visible and (not charts or canvas>=2 and 'Tổng hợp 7 ngày' in visible):break
                    time.sleep(.25)
                else:raise RuntimeError(f'Browser criterion failed {label}: '+visible[-1200:])
                assert not browser.value("document.querySelector('[data-testid=\"stException\"]') !== null")
                assert 'TEST FIXTURE' not in visible
                assert 'do not guarantee 90% coverage' in visible
                if charts:assert 'Training cutoff:' in visible and domain in visible
                time.sleep(.4)
                shot=browser.send('Page.captureScreenshot',dict(format='png',captureBeyondViewport=True,fromSurface=True))
                path=shots/f'{label}.png';path.write_bytes(base64.b64decode(shot['data']));(shots/f'{label}.txt').write_text(visible)
                receipt['screenshots'].append(dict(case=label,domain=domain,horizon=n,as_of=asof,status=expected,
                    path=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),canvas_count=canvas,real_render=True))
                print('BROWSER_PASS',label,flush=True)
        finally:browser.close()
        receipt['status']='PASS'
    except Exception as exc:
        receipt.update(status='FAIL',error=f'{type(exc).__name__}: {exc}');raise
    finally:
        for child in reversed(children):
            if child.poll() is None:child.terminate()
        for child in reversed(children):
            try:child.wait(timeout=10)
            except subprocess.TimeoutExpired:child.kill();child.wait()
        for log in logs:log.close()
        receipt.update(owned_processes_cleaned_up=True,finished_utc=datetime.now(timezone.utc).isoformat())
        resources['sampled_peak_RSS_bytes']=rss
        resources['sample_method']='ps rss after requests and ~250ms browser polls; sampled peak can undercount transient UI allocations'
        if (OUT/'api-resource.json').is_file():resources['API_peak_RSS_exit_receipt']=json.loads((OUT/'api-resource.json').read_text())
        (OUT/'browser-smoke.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
        (OUT/'resource-usage.json').write_text(json.dumps(resources,ensure_ascii=False,indent=2)+'\n')
    return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--api',type=int);args=parser.parse_args()
    if args.api:api_server(args.api)
    else:print(json.dumps(run(),indent=2))
