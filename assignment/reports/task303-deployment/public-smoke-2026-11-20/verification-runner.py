"""Bounded, unauthenticated public release/API verification; no fitting/scoring."""
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import quote
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import httpx

ROOT = Path('/Users/minhdt/Desktop/Project BA')
STAGE = ROOT / 'build/task303-release-v2'
OUT = ROOT / 'reports/task303-deployment/public-smoke-2026-11-20'
API = 'https://ba-enrollment-api.onrender.com'
UI = 'https://ba-edtech-5vyfjyfyujf5uexzc2jfya.streamlit.app'
REPO = 'Luf123B57t/BA-Edtech'
BRANCH = 'task303-release-v2'
PIN = 'ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e'
OUT.mkdir(exist_ok=False)
checks = []
receipts = []
started = datetime.now(timezone.utc).isoformat()


def save(name, body):
    (OUT/name).write_text(json.dumps(body, ensure_ascii=False, indent=2)+'\n')


def check(name, predicate, details=None):
    result = dict(name=name, status='PASS' if predicate else 'FAIL', details=details)
    checks.append(result)
    if not predicate:
        print('FAIL', name, flush=True)
    return predicate


def request(client, method, url, **kw):
    t = time.perf_counter()
    r = client.request(method, url, **kw)
    receipt = dict(method=method, url=url, status_code=r.status_code,
                   elapsed_seconds=time.perf_counter()-t,
                   body_sha256=hashlib.sha256(r.content).hexdigest(), bytes=len(r.content))
    # Never inspect/export credentials, cookies, auth headers, or Git author identities.
    receipt['headers'] = {k:r.headers[k] for k in ('content-type','cache-control','x-content-type-options','x-request-id') if k in r.headers}
    if url.startswith(API):
        receipt['request'] = kw.get('json')
        try: receipt['response'] = r.json()
        except ValueError: pass
    receipts.append(receipt)
    return r


fatal = None
github = {}
ui = {}
try:
    with httpx.Client(timeout=30, trust_env=False, follow_redirects=False) as client:
        local_manifest = (STAGE/'release-manifest.json').read_bytes()
        check('local_v2_manifest_pin', hashlib.sha256(local_manifest).hexdigest() == PIN)
        repo_response = request(client, 'GET', f'https://api.github.com/repos/{REPO}')
        repo = repo_response.json()
        check('github_public_repository', repo_response.status_code == 200 and repo.get('private') is False and repo.get('full_name','').lower() == REPO.lower())
        branch_response = request(client, 'GET', f'https://api.github.com/repos/{REPO}/branches/{BRANCH}')
        branch = branch_response.json()
        commit = branch['commit']['sha']
        tree = request(client, 'GET', f'https://api.github.com/repos/{REPO}/git/trees/{commit}?recursive=1').json()
        local_files = {p.relative_to(STAGE).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in STAGE.rglob('*') if p.is_file()}
        remote_files = sorted(t['path'] for t in tree['tree'] if t['type'] == 'blob')
        check('github_exact_15_file_allowlist', not tree.get('truncated') and remote_files == sorted(local_files) and len(remote_files) == 15)
        payloads = []
        for path, expected in sorted(local_files.items()):
            r = request(client, 'GET', f'https://raw.githubusercontent.com/{REPO}/{commit}/{quote(path, safe="/")}')
            actual = hashlib.sha256(r.content).hexdigest()
            match = r.status_code == 200 and actual == expected
            check('github_sha256:'+path, match)
            payloads.append(dict(path=path, expected_sha256=expected, actual_sha256=actual, status='MATCH' if match else 'MISMATCH'))
        github = dict(status='PASS' if all(p['status']=='MATCH' for p in payloads) else 'FAIL', repository_url=f'https://github.com/{REPO}', branch=BRANCH,
                      commit_sha=commit, visibility='PUBLIC', manifest_sha256=PIN, files=payloads, changed_by_agent=False,
                      publication_metadata_caveat='Frozen NOTICE/manifest still name original ba-enrollment-release proposal; actual owner-selected destination is BA-Edtech. Bytes preserved.')
        save('github-verification.json', github)
        print('GITHUB_HASHES', sum(p['status']=='MATCH' for p in payloads), '/15', flush=True)

        check('cloud_readiness_200', request(client, 'GET', API+'/health/ready').json() == {'status':'READY','service_version':'TASK301-local-artifact-v1'})
        check('cloud_liveness_200', request(client, 'GET', API+'/health/live').status_code == 200)
        docs = request(client, 'GET', API+'/docs')
        check('cloud_docs_200', docs.status_code == 200 and 'swagger-ui' in docs.text)
        with ZipFile(STAGE/'data/responses.zip') as archive:
            metadata = request(client, 'GET', API+'/metadata')
            check('metadata_exact_frozen_66_snapshots', metadata.status_code == 200 and metadata.json() == json.loads(archive.read('metadata.json')) and len(metadata.json()['snapshots']) == 66)
            for category in ('STEM','Social Sciences'):
                for n in range(1,57):
                    body = dict(grouping=dict(level='published_domain',code=category), as_of='2026-08-13', horizon_days=n)
                    r = request(client, 'POST', API+'/forecast', json=body)
                    actual = r.json()
                    request_id = actual.pop('request_id', None)
                    expected = json.loads(archive.read(f'H{28 if n<=28 else 56}/955/{category}/{n}.json'))
                    days = [(date(2026,8,13)+timedelta(days=i)).isoformat() for i in range(1,n+1)]
                    good = (r.status_code == 200 and actual == expected and request_id == r.headers.get('x-request-id')
                            and len(actual['predictions']) == n and [p['date'] for p in actual['predictions']] == days
                            and all(p['point'] >= 0 and p['interval_status'] in ('EXPLORATORY','UNAVAILABLE') for p in actual['predictions']))
                    check(f'cloud_exact_frozen_forecast:{category}:N{n}', good,
                          dict(status_code=r.status_code, interval_status=actual.get('interval_status'), protocol=actual.get('protocol')))
                    if n in (28,56): print('FORECAST_PARITY_PASS', category, n, flush=True)
            body = dict(grouping=dict(level='published_domain',code='Social Sciences'),as_of='2025-03-25',horizon_days=8)
            r = request(client,'POST',API+'/forecast',json=body)
            result = r.json()
            check('cloud_unavailable_intervals_point_first', r.status_code == 200 and result['interval_status']=='UNAVAILABLE' and all(p['lower'] is None and p['upper'] is None for p in result['predictions']))
            original = dict(grouping=dict(level='published_domain',code='STEM'),as_of='2026-08-13',horizon_days=28)
            cases = [
                ('strict_exploratory_409', {**original,'interval_mode':'require_calibrated'}, 409, 'INSUFFICIENT_CALIBRATION'),
                ('strict_unavailable_409', {**body,'interval_mode':'require_calibrated'}, 409, 'INSUFFICIENT_CALIBRATION'),
                ('invalid_zero_horizon', {**original,'horizon_days':0}, 422, 'INVALID_REQUEST'),
                ('invalid_57_horizon', {**original,'horizon_days':57}, 422, 'INVALID_REQUEST'),
                ('invalid_boolean_horizon', {**original,'horizon_days':True}, 422, 'INVALID_REQUEST'),
                ('invalid_float_horizon', {**original,'horizon_days':2.5}, 422, 'INVALID_REQUEST'),
                ('invalid_extra_field', {**original,'future_target':123}, 422, 'INVALID_REQUEST'),
                ('unsupported_module', {**original,'grouping':dict(level='module',code='AAA')}, 422, 'UNSUPPORTED_GROUPING'),
                ('invalid_asof', {**original,'as_of':'not-a-date'}, 422, 'INVALID_REQUEST'),
                ('ineligible_asof', {**original,'as_of':'2026-08-14'}, 409, 'INSUFFICIENT_POINT_HISTORY'),
                ('future_asof', {**original,'as_of':'2027-01-01'}, 409, 'INSUFFICIENT_POINT_HISTORY'),
                ('model_version_mismatch', {**original,'expected_model_version':'wrong'}, 409, 'VERSION_MISMATCH'),
                ('data_version_mismatch', {**original,'expected_data_version':'wrong'}, 409, 'VERSION_MISMATCH'),
                ('mapping_version_mismatch', {**original,'expected_mapping_version':'wrong'}, 409, 'VERSION_MISMATCH'),
            ]
            for name, body, status, code in cases:
                r = request(client,'POST',API+'/forecast',json=body)
                error = r.json()
                check('cloud_error:'+name, r.status_code==status and error.get('error_code')==code and error.get('request_id')==r.headers.get('x-request-id') and isinstance(error.get('details'),dict))
            root = request(client,'GET',API+'/')
            check('cloud_root_404_expected', root.status_code==404 and root.json().get('error_code')=='NOT_FOUND')
            wrong = request(client,'GET',API+'/forecast')
            check('cloud_wrong_method_405', wrong.status_code==405 and wrong.json().get('error_code')=='METHOD_NOT_ALLOWED')
            first = request(client,'POST',API+'/forecast',json=original,headers={'X-Request-ID':'task303-public-determinism'})
            second = request(client,'POST',API+'/forecast',json=original,headers={'X-Request-ID':'task303-public-determinism'})
            check('cloud_deterministic_fixed_request_id', first.status_code==second.status_code==200 and first.content==second.content)
            check('cloud_security_response_headers', first.headers.get('cache-control')=='no-store' and first.headers.get('x-content-type-options')=='nosniff')
        public_ui = request(client,'GET',UI+'/')
        # Stop at anonymous front-door redirect. No sign-in/session extraction/browser reopening.
        ui = dict(url=UI, direct_http_status=public_ui.status_code,
                  redirect_origin='https://share.streamlit.io' if public_ui.headers.get('location','').startswith('https://share.streamlit.io/') else None,
                  automated_browser='NOT_RUN; owner requested no automatic browser reopening',
                  anonymous_render='OWNER_CONFIRMED_IN_INCOGNITO; NOT_INDEPENDENTLY_BROWSER_VERIFIED',
                  owner_screenshot='STEM N35, as_of2026-08-13, history/forecast/interval chart, versions and provenance visible',
                  caveat='HTTP303 front-door redirect alone does not establish private/public app accessibility')
        save('dashboard-observation.json',ui)
except Exception as exc:
    fatal = f'{type(exc).__name__}: {exc}'
    check('verification_runner_completed',False,dict(error=fatal))
finally:
    with (OUT/'http-receipts.jsonl').open('w') as out:
        for row in receipts:out.write(json.dumps(row,ensure_ascii=False)+'\n')
    failed = [c for c in checks if c['status']=='FAIL']
    summary = dict(status='PASS' if not failed else 'FAIL', started_utc=started, finished_utc=datetime.now(timezone.utc).isoformat(),
                   checks=len(checks), passed=len(checks)-len(failed), failed=len(failed), http_requests=len(receipts),
                   api_http_requests=sum(r['url'].startswith(API) for r in receipts), github=github, dashboard=ui, fatal_error=fatal,
                   cases=checks, scope='PUBLIC_HTTP_ONLY; exact frozen serving responses, no training/scoring/calibration/evaluation rerun',
                   scientific_integrity='INHERITED210/210_MATCH; no scientific input/code changed in this verification',
                   not_verified=['Independent browser cloud screenshots/interaction','Provider account billing/quota settings (owner confirmed only)','Cloud restart/cold-start replay','Cloud forced503/missing-artifact mutation intentionally NOT_RUN'],
                   task303_status='IN_PROGRESS; public API/release verified, remaining cloud acceptance evidence pending')
    save('verification.json',summary)
    suite = ET.Element('testsuite',name='TASK303.public_http_smoke',tests=str(len(checks)),failures=str(len(failed)),errors='0',timestamp=started)
    for c in checks:
        case = ET.SubElement(suite,'testcase',classname='TASK303.PublicHTTP',name=c['name'])
        if c['status']=='FAIL': ET.SubElement(case,'failure',message='Observed check failed').text=json.dumps(c.get('details'))
    ET.ElementTree(suite).write(OUT/'smoke-junit.xml',encoding='utf-8',xml_declaration=True)
    (OUT/'exit-code.txt').write_text('1\n' if failed else '0\n')
    print(json.dumps(dict(status=summary['status'],checks=summary['checks'],passed=summary['passed'],failed=summary['failed'],http_requests=len(receipts),out=str(OUT),error=fatal)),flush=True)
raise SystemExit(1 if failed else 0)
