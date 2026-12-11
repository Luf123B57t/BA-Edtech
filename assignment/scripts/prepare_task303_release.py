"""Local allowlist export of frozen serving responses; never uploads or fits."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','LOKY_MAX_CPU_COUNT'):
    os.environ[name] = '1'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def encode(doc): return json.dumps(doc,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()


def prepare(destination):
    # Dependencies needed only at local export, absent from remote API environment.
    import pandas as pd
    import pyarrow as pa
    import pyarrow.parquet as pq
    from src.api.app import ForecastStore, ForecastRequest
    from deploy.task303.release import VERSION
    dest = Path(destination).resolve()
    if dest.exists(): raise ValueError('DESTINATION_EXISTS_NO_OVERWRITE')
    store = ForecastStore.from_root(ROOT)  # Original full ancestry validation, no bypass.
    pins = json.loads((ROOT/'reports/task303-preflight/protected-before.json').read_text())
    assert all(sha(ROOT/p)==h for p,h in pins.items()), 'Protected source changed before export'
    dest.mkdir(parents=True); (dest/'data').mkdir()
    metadata = store.info(); count = 0
    with ZipFile(dest/'data/responses.zip','w',compression=ZIP_DEFLATED,compresslevel=9) as archive:
        def put(name,body):
            info=ZipInfo(name,date_time=(1980,1,1,0,0,0)); info.compress_type=ZIP_DEFLATED
            archive.writestr(info,encode(body),compresslevel=9)
        put('metadata.json',metadata)
        for (h,o,cat),snapshot in sorted(store.catalog.items()):
            for n in range(1 if h==28 else 29,h+1):
                request = ForecastRequest(grouping=dict(level='published_domain',code=cat),
                    as_of=(pd.Timestamp('2024-01-01')+pd.Timedelta(days=o)).date().isoformat(),horizon_days=n)
                body = store.forecast(request)  # Pure original serving; no labels/fit/scoring.
                assert body['interval_status'] in ('EXPLORATORY','UNAVAILABLE')
                assert all(p['interval_status'] in ('EXPLORATORY','UNAVAILABLE') for p in body['predictions'])
                assert not body['provenance'].get('test_fixture')
                put(f'H{h}/{o}/{cat}/{n}.json',body); count += 1
            print(f'EXPORTED H{h} o{o} {cat}',flush=True)
    columns=['scenario_id','published_domain','date','time_index','category_enrollments']
    origins=sorted({o for _,o,_ in store.catalog}); indexes=sorted({i for o in origins for i in range(o-89,o+1)})
    # Predicate applied before target I/O; only authorized union of served history.
    frame=pq.read_table(ROOT/'data/features/category-enrollment.parquet',columns=columns,
        filters=[('scenario_id','=','SIM_42_MAIN'),('time_index','in',indexes)]).to_pandas()
    frame=frame.sort_values(['published_domain','time_index']).reset_index(drop=True)
    assert len(frame)==len(indexes)*2 and frame.time_index.max()==max(origins)
    history=pa.Table.from_pandas(frame,preserve_index=False).replace_schema_metadata({b'provenance':b'SYNTHETIC_CATEGORY_DERIVED_PROJECTION',
        b'source_sha256':store.metadata['data_version'].encode(),b'calendar':b'ASSUMED'})
    pq.write_table(history,dest/'data/history.parquet',compression='zstd',version='2.6')
    names=['api.py','dashboard.py','release.py','render.yaml','requirements-api.lock','requirements.txt',
           'settings.example.toml','NOTICE.md','.gitignore','.python-version','.streamlit/config.toml']
    for name in names:
        # render/python/ignore/notice/config are repository-root configuration.
        target=dest/name if name in ('render.yaml','NOTICE.md','.gitignore','.python-version','.streamlit/config.toml') else dest/'deploy/task303'/name
        target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(ROOT/'deploy/task303'/name,target)
    (dest/'app').mkdir(); shutil.copyfile(ROOT/'app/dashboard.py',dest/'app/dashboard.py')
    # Streamlit searches entrypoint directory first for requirements; exact UI pins live there.
    source_pins={p:sha(ROOT/p) for p in ('src/api/app.py','src/models/intervals.py','app/dashboard.py',
        'reports/task301-checks/serving-manifest.json',*store.metadata['input_hashes'])}
    files=[]
    for path in sorted(dest.rglob('*')):
        if path.is_file():
            rel=path.relative_to(dest).as_posix()
            files.append(dict(path=rel,bytes=path.stat().st_size,sha256=sha(path),
                classification='REQUIRED_ATTRIBUTION' if path.name=='NOTICE.md' else 'REQUIRED_RUNTIME',
                publication='PENDING_OWNER_EXACT_RELEASE_APPROVAL',
                provenance=('DERIVED_SERVING_VIEW_FROM_VERIFIED_TASK301' if rel.startswith('data/') else 'PROJECT_RUNTIME_OR_CONFIG')))
    manifest=dict(version=VERSION,scientific_paths=66,response_variants=count,files=files,
        data_version=store.metadata['data_version'],model_recipe_sha256=store.metadata['model_recipe_sha256'],
        recipe_sha256=store.metadata['recipe_sha256'],generator_version=store.metadata['generator_version'],
        source_hashes=source_pins,source_validation='LOCAL_ORIGINAL_FULL_CONTEXT_V2_PASS; REMOTE_ONLY_RELEASE_PINS',
        historical_projection=dict(columns=columns,rows=len(frame),min_index=min(indexes),max_index=max(indexes),
            original_data_version=store.metadata['data_version'],no_future_of_latest_eligible_asof=True),
        actual_interval_statuses=['EXPLORATORY','UNAVAILABLE'],external_deployment='NOT_STARTED')
    (dest/'release-manifest.json').write_bytes(encode(manifest)+b'\n')
    assert all(sha(ROOT/p)==h for p,h in pins.items()), 'Protected source changed during export'
    print(json.dumps(dict(status='LOCAL_EXPORT_PASS',destination=str(dest),manifest_sha256=sha(dest/'release-manifest.json'),
        files=len(files)+1,bytes=sum(x['bytes'] for x in files)+(dest/'release-manifest.json').stat().st_size,
        scientific_paths=66,response_variants=count,history_rows=len(frame))))
    return manifest


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--output',type=Path,default=ROOT/'build/task303-release'); args=parser.parse_args()
    prepare(args.output)
