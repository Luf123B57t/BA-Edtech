"""Local browser evidence for TASK302; existing Chrome, no browser downloads.

--fixture-api starts a separate controlled CALIBRATED test API, never production.
Normal execution owns and cleans up only its own isolated local child processes.
"""
from __future__ import annotations
import argparse
import base64
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
for name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS","LOKY_MAX_CPU_COUNT"):
    os.environ[name]="1"


def fixture_api(port):
    import numpy as np
    import uvicorn
    from src.api.app import ForecastStore,create_app
    from src.models import intervals as it
    store=ForecastStore.from_root(ROOT)
    original_band=store.band;original_forecast=store.forecast
    errors=np.random.default_rng(302).normal(size=200)
    def band(point,h,o,cat,unit,position):
        result=original_band(point,h,o,cat,unit,position)
        value=it.interval(float(point),errors,independence=True,credible_heldout=True)
        assert value["status"]=="CALIBRATED"
        result.update(lower=value["lower"],upper=value["upper"],interval_status="CALIBRATED",interval_level=.9,
            interval_method=it.POLICY["method"])
        result["calibration_evidence"].update(test_fixture="CONTROLLED_ELIGIBLE_UI_FIXTURE_ONLY",
            n_raw=200,candidate_origin_blocks=200,n_effective=value["n_effective"],independence="ASSERTED_TEST_FIXTURE")
        return result
    def forecast(request):
        result=original_forecast(request)
        result["provenance"]["test_fixture"]="CONTROLLED_ELIGIBLE_UI_FIXTURE_ONLY"
        return result
    store.band=band;store.forecast=forecast
    uvicorn.run(create_app(store),host="127.0.0.1",port=port,log_level="warning")


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0));return sock.getsockname()[1]


def get_json(url):
    with urllib.request.urlopen(url,timeout=3) as response:return json.load(response)


def wait_http(url,timeout=70):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:
            with urllib.request.urlopen(url,timeout=2) as response:
                if response.status==200:return
        except OSError:pass
        time.sleep(.25)
    raise RuntimeError("Local startup timeout: "+url)


class CDP:
    def __init__(self,url):
        from websockets.sync.client import connect
        self.ws=connect(url,max_size=None,open_timeout=10);self.sequence=0
    def send(self,method,params=None):
        self.sequence+=1;number=self.sequence
        self.ws.send(json.dumps(dict(id=number,method=method,params=params or {})))
        while True:
            message=json.loads(self.ws.recv(timeout=25))
            if message.get("id")==number:
                if "error" in message:raise RuntimeError(str(message["error"]))
                return message.get("result",{})
    def value(self,expression):
        result=self.send("Runtime.evaluate",dict(expression=expression,returnByValue=True))
        if "exceptionDetails" in result:raise RuntimeError(str(result["exceptionDetails"]))
        return result["result"].get("value")
    def close(self):self.ws.close()


def run():
    output=ROOT/"reports/task302-run";shots=output/"screenshots"
    assert not shots.exists(),"Do not overwrite prior screenshot evidence"
    shots.mkdir();scratch=Path(tempfile.mkdtemp(prefix="task302-browser-",dir="/private/tmp"))
    chrome=Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    processes=[];handles=[];receipt=dict(started_utc=datetime.now(timezone.utc).isoformat(),screenshots=[],scope="LOCAL_ONLY",
        browser=str(chrome),real_API_unchanged=True,model_fitting=False,scoring=False,fixture="CALIBRATED is controlled TEST FIXTURE only")
    def spawn(label,command,env=None):
        log=(output/(label+".log")).open("w");handles.append(log)
        child=subprocess.Popen(command,cwd=ROOT,env=env or os.environ.copy(),stdout=log,stderr=subprocess.STDOUT)
        processes.append(child);receipt.setdefault("processes",[]).append(dict(label=label,pid=child.pid,command=command))
        return child
    try:
        assert chrome.exists(),"Existing Chrome unavailable; no browser downloaded"
        api_port,fixture_port,ui_port,fixture_ui,cdp_port=[free_port() for _ in range(5)]
        python=str(ROOT/".venv-task302/bin/python")
        spawn("api-local-smoke",[python,"-m","uvicorn","src.api.app:app","--host","127.0.0.1","--port",str(api_port)])
        spawn("api-controlled-fixture",[python,str(Path(__file__).resolve()),"--fixture-api",str(fixture_port)])
        wait_http(f"http://127.0.0.1:{api_port}/health/ready")
        wait_http(f"http://127.0.0.1:{fixture_port}/health/ready")
        for label,port,backend in (("streamlit-real",ui_port,api_port),("streamlit-test-fixture",fixture_ui,fixture_port)):
            env=os.environ.copy();env["TASK302_API_URL"]=f"http://127.0.0.1:{backend}"
            spawn(label,[python,"-m","streamlit","run","app/dashboard.py","--server.address=127.0.0.1",f"--server.port={port}",
                "--server.headless=true","--browser.gatherUsageStats=false","--server.fileWatcherType=none"],env)
            wait_http(f"http://127.0.0.1:{port}/_stcore/health")
        spawn("chrome-headless",[str(chrome),"--headless=new","--no-first-run","--no-default-browser-check",
            "--disable-background-networking","--disable-component-update","--disable-sync",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1",
            f"--user-data-dir={scratch/'profile'}",f"--remote-debugging-port={cdp_port}","about:blank"])
        wait_http(f"http://127.0.0.1:{cdp_port}/json/version")
        targets=get_json(f"http://127.0.0.1:{cdp_port}/json/list");page=next(t for t in targets if t["type"]=="page")
        browser=CDP(page["webSocketDebuggerUrl"])
        try:
            browser.send("Page.enable");browser.send("Emulation.setDeviceMetricsOverride",dict(width=1440,height=1900,deviceScaleFactor=1,mobile=False))
            cases=[("exploratory",ui_port,"2026-08-13","28","0","EXPLORATORY",False),
                   ("unavailable",ui_port,"2025-03-25","28","0","UNAVAILABLE",False),
                   ("calibrated-TEST-FIXTURE",fixture_ui,"2026-08-13","28","0","CALIBRATED",True),
                   ("strict-409",ui_port,"2026-08-13","28","1","INSUFFICIENT_CALIBRATION",False)]
            for name,port,asof,n,strict,expected,fixture in cases:
                url=f"http://127.0.0.1:{port}/?domain=STEM&as_of={asof}&horizon={n}&strict={strict}"
                browser.send("Page.navigate",dict(url=url))
                end=time.monotonic()+60;text="";canvas=0
                while time.monotonic()<end:
                    text=browser.value("document.body.innerText") or ""
                    canvas=browser.value("document.querySelectorAll('canvas').length") or 0
                    if expected in text and ((strict=="1" and "Chưa" not in text) or (canvas>=2 and "Tổng hợp 7 ngày" in text)):
                        break
                    time.sleep(.25)
                else:raise RuntimeError("Rendered UI criterion failed: "+name+"; "+text[-1800:])
                if fixture:assert "TEST FIXTURE" in text
                assert not browser.value("document.querySelector('[data-testid=\"stException\"]') !== null"),text
                time.sleep(.5)
                screenshot=browser.send("Page.captureScreenshot",dict(format="png",captureBeyondViewport=True,fromSurface=True))
                path=shots/(name+".png");path.write_bytes(base64.b64decode(screenshot["data"]))
                (shots/(name+".txt")).write_text(text)
                receipt["screenshots"].append(dict(case=name,url=url,as_of=asof,horizon=int(n),expected_status=expected,
                    TEST_FIXTURE=fixture,canvas_count=canvas,path=str(path.relative_to(ROOT)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    assertion="Real browser-rendered Streamlit UI; API forecast paths; no screenshot fabrication"))
                print("SCREENSHOT_PASS",name,flush=True)
        finally:browser.close()
        receipt.update(status="PASS",DEMO01="PASS_LOCAL_REAL_BANDS_WITH_MARKED_CALIBRATED_FIXTURE",finished_utc=datetime.now(timezone.utc).isoformat())
    except Exception as error:
        receipt.update(status="FAIL_OR_NOT_VERIFIED",error_type=type(error).__name__,error=str(error),finished_utc=datetime.now(timezone.utc).isoformat())
        raise
    finally:
        for child in reversed(processes):
            if child.poll() is None:child.terminate()
        for child in reversed(processes):
            try:child.wait(timeout=8)
            except subprocess.TimeoutExpired:child.kill();child.wait()
        for handle in handles:handle.close()
        receipt["owned_processes_cleaned_up"]=True
        (output/"browser-smoke.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
    return receipt


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--fixture-api",type=int);args=parser.parse_args()
    if args.fixture_api:fixture_api(args.fixture_api)
    else:print(json.dumps(run(),ensure_ascii=False,indent=2))
