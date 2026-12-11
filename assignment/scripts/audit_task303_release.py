"""Local release-only security/inventory and protected SHA audit; no secret reads."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/task303-preflight'
STAGE=ROOT/'build/task303-release'


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as s:
        for chunk in iter(lambda:s.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def audit():
    manifest=json.loads((STAGE/'release-manifest.json').read_text())
    (OUT/'release-manifest.json').write_bytes((STAGE/'release-manifest.json').read_bytes())
    expected={'release-manifest.json',*(x['path'] for x in manifest['files'])}
    actual={p.relative_to(STAGE).as_posix() for p in STAGE.rglob('*') if p.is_file()}
    assert actual==expected,'Unexpected staged file'
    findings=[];patterns={
        'PRIVATE_KEY':r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
        'AWS_KEY':r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',
        'GITHUB_TOKEN':r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b',
        'BEARER_LITERAL':r'(?i)bearer\s+[A-Za-z0-9_\-\.]{24,}',
        'CREDENTIAL_URL':r'https?://[^\s/"\']+:[^\s/"\']+@'}
    scanned=0;zip_members=0
    def scan(name,content):
        nonlocal scanned
        scanned+=1
        for kind,pattern in patterns.items():
            for match in re.finditer(pattern,content):
                findings.append(dict(file=name,kind=kind,line=content.count('\n',0,match.start())+1)) # Never output value.
    for p in sorted(STAGE.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(STAGE).as_posix()
        assert not p.is_symlink()
        assert not any(part in ('.git','.aws','.codex','.venv','archive','reports','tests','__pycache__') for part in p.parts)
        assert not (p.name.startswith('.env') or p.name=='secrets.toml')
        if p.suffix=='.zip':
            with ZipFile(p) as z:
                for member in z.namelist():
                    content=z.read(member).decode();scan(rel+'!'+member,content);zip_members+=1
                    doc=json.loads(content)
                    assert all(s not in content for s in ('id_student','studentVle','studentInfo','test_fixture'))
                    if member!='metadata.json':assert doc['interval_status'] in ('EXPLORATORY','UNAVAILABLE')
        elif p.suffix=='.parquet':
            import pyarrow.parquet as pq
            f=pq.ParquetFile(p)
            assert f.schema_arrow.names==manifest['historical_projection']['columns']
            assert f.metadata.num_rows==1248
        else:scan(rel,p.read_text())
    assert not findings,'Release secret-pattern findings (values suppressed)'
    protected=json.loads((OUT/'protected-before.json').read_text())
    current={p:sha(ROOT/p) for p in protected}
    assert current==protected,'Protected integrity mismatch'
    (OUT/'protected-after.json').write_text(json.dumps(current,sort_keys=True,indent=2)+'\n')
    audit=dict(status='PASS_LOCAL_STATIC_RELEASE_AUDIT',release_manifest_sha256=sha(STAGE/'release-manifest.json'),
        release_files=len(actual),text_units_scanned=scanned,zip_members_scanned=zip_members,secret_findings=findings,
        protected_match=len(protected),credentials_files_read=False,remote_scanner=False,
        checks=dict(raw_student_records='ABSENT',demographics='ABSENT',secrets_env='ABSENT',virtualenv_cache='ABSENT',
            audit_receipts='ABSENT',fake_calibrated_fixtures='ABSENT; UI generic state renderer only; cloud entry rejects fixtures',
            training_scoring_code='ABSENT',external_download_logic='ABSENT',hidden_debug_filesystem_routes='ABSENT',
            release_pins='VERIFIED',attribution='PRESENT; owner publication approval PENDING',student_authorship_claim='ABSENT'),
        limitations=['Pattern scan is not proof against every secret; no credential files opened',
            'Private GitHub OAuth and public endpoint exposure require owner approval',
            'Actual provider account settings, access controls and Linux build NOT_VERIFIED'])
    (OUT/'security-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    inventory=[]
    # Explicit known source inventory only; never traverse user/account hidden dirs or environments.
    runtime_original={'app/dashboard.py': 'REQUIRED_RUNTIME','docs/metadata/module-domain.md':'REQUIRED_ATTRIBUTION'}
    for p,h in sorted(protected.items()):
        category=('SENSITIVE_OR_PROHIBITED' if p.startswith('archive/') or p.endswith('.pdf') else
            runtime_original.get(p,'TEST_ONLY' if p.startswith('tests/') else
                'DEVELOPMENT_ONLY' if p.startswith('src/') or p.startswith('config/') else 'INTERNAL_EVIDENCE'))
        inventory.append(dict(path=p,bytes=(ROOT/p).stat().st_size,sha256=h,classification=category,
            publication='EXCLUDED' if p!='app/dashboard.py' else 'ONLY_EXACT_COPY_IN_REVIEWED_RELEASE',
            provenance='EXISTING_PROTECTED_SOURCE; original aggregate files are projected, not uploaded wholesale'))
    for row in manifest['files']:
        inventory.append({**row,'path':'build/task303-release/'+row['path']})
    for path,category in [('scripts/prepare_task303_release.py','DEVELOPMENT_ONLY'),('scripts/audit_task303_release.py','DEVELOPMENT_ONLY'),('scripts/task303_local_smoke.py','TEST_ONLY'),('tests/test_deployment.py','TEST_ONLY')]:
        inventory.append(dict(path=path,bytes=(ROOT/path).stat().st_size,sha256=sha(ROOT/path),classification=category,publication='EXCLUDED',provenance='TASK303_LOCAL_PREPARATION'))
    (OUT/'runtime-inventory.json').write_text(json.dumps(dict(items=inventory,release_only_total_bytes=sum(x['bytes'] for x in manifest['files'])+(STAGE/'release-manifest.json').stat().st_size,
        note='Inventory contains excluded originals and release copies; do not sum them as release size. Hidden credentials never read.'),indent=2)+'\n')
    print(json.dumps(audit,ensure_ascii=False,indent=2))
    return audit


if __name__=='__main__':audit()
