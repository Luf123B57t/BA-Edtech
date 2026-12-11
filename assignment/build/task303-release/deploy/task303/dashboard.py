"""Cloud entrypoint; original TASK302 validators/visuals remain unchanged."""
from __future__ import annotations
from contextlib import nullcontext
import json
import math
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
import httpx
import pandas as pd
import pyarrow.parquet as pq
import streamlit as st
from app import dashboard as core
from deploy.task303 import release

WARNING = 'Forecasts use synthetic enrollment data. Prediction intervals are exploratory and do not guarantee 90% coverage.'


def api_url(value, allowed, local=False):
    """Operator-only exact origins; no redirects, proxies or arbitrary UI URL."""
    if local: return core.local_api_url(value)
    u = urlsplit(value)
    core.require(u.scheme == 'https' and u.hostname is not None and u.port in (None, 443)
        and u.username is None and u.password is None and u.path in ('','/') and not u.query and not u.fragment,
        'Cloud API phải là HTTPS origin, không credentials/path/query.')
    normalized = value.rstrip('/')
    core.require(normalized in allowed and re.fullmatch(r'https://[a-z0-9-]+\.onrender\.com', normalized) is not None,
        'API origin chưa được operator allowlist chính xác.')
    return normalized


def history(root, body, days=90):
    doc = release.verify(root)
    core.require(doc['data_version'] == body['data_version'], 'Historical source version mismatch.')
    o = int((pd.Timestamp(body['training_cutoff']) - core.ANCHOR).days); cat = body['grouping']['code']
    core.require(cat in core.DOMAINS and pd.Timestamp(body['as_of']).tz_localize(None).normalize() == pd.Timestamp(body['training_cutoff']), 'Historical cutoff sai.')
    frame = pq.read_table(Path(root)/'data/history.parquet',
        columns=['scenario_id','published_domain','date','time_index','category_enrollments'],
        filters=[('scenario_id','=','SIM_42_MAIN'),('published_domain','=',cat),
                 ('time_index','>=',max(0,o-days+1)),('time_index','<=',o)]).to_pandas().sort_values('date').reset_index(drop=True)
    core.require(frame.time_index.tolist() == list(range(max(0,o-days+1),o+1)) and frame.published_domain.eq(cat).all()
        and frame.date.eq(core.ANCHOR+pd.to_timedelta(frame.time_index,unit='D')).all()
        and frame.category_enrollments.notna().all() and frame.category_enrollments.ge(0).all()
        and frame.category_enrollments.eq(frame.category_enrollments.round()).all(), 'Historical window/schema invalid.')
    frame.attrs = dict(source='data/history.parquet', source_data_version=doc['data_version'],
        sha256=next(x['sha256'] for x in doc['files'] if x['path']=='data/history.parquet'),
        semantic_label_read_max_index=o, provenance='SYNTHETIC_CATEGORY_DERIVED_PROJECTION')
    return frame


def main(client=None):
    st.set_page_config(page_title='Synthetic Enrollment Forecast', layout='wide')
    st.title('Synthetic Enrollment Forecast')
    st.warning(WARNING)
    st.caption('SYNTHETIC DEMO · Immutable approved snapshots; không phải live enrollment demand hoặc production service.')
    try:
        doc = release.verify(ROOT)
        # Nonsecret operator config. Community Cloud supports top-level secrets as env vars;
        # never inspect or ship an actual secrets.toml file.
        url = api_url(os.environ.get('TASK303_API_URL',''),
            os.environ.get('TASK303_ALLOWED_API_ORIGINS','').split(','), os.environ.get('TASK303_LOCAL')=='1')
        timeout = float(os.environ.get('TASK303_API_TIMEOUT','75'))
        core.require(math.isfinite(timeout) and 1 <= timeout <= 120, 'API timeout phải 1..120 giây.')
        with (nullcontext(client) if client is not None else httpx.Client(base_url=url, timeout=timeout,
                trust_env=False, follow_redirects=False)) as http:
            meta = core.validate_metadata(core.api_json(http,'GET','/metadata'))
            core.require(meta['data_version'] == doc['data_version'], 'API/release data version mismatch.')
            first = not st.session_state.get('_task303_initialized',False)
            qdomain = st.query_params.get('domain','STEM') if first else 'STEM'
            qn = st.query_params.get('horizon','28') if first else '28'
            core.require(qdomain in core.DOMAINS and re.fullmatch(r'\d+',qn) is not None and 1 <= int(qn) <= 56, 'Query domain/horizon không hợp lệ.')
            st.sidebar.header('Chọn forecast'); st.sidebar.caption(f'API: {url}')
            domain = st.sidebar.selectbox('Published domain',core.DOMAINS,index=core.DOMAINS.index(qdomain),key='domain')
            n = st.sidebar.slider('Horizon N (ngày)',1,56,int(qn),key='horizon')
            snapshots = core.eligible_snapshots(meta,domain,n)
            core.require(bool(snapshots),'Không có eligible snapshot.')
            dates = [s['as_of'] for s in snapshots]; requested = st.query_params.get('as_of') if first else None
            core.require(requested is None or requested in dates,'Query as_of không eligible.')
            asof = st.sidebar.selectbox('As-of (UTC end-of-day)',dates,index=dates.index(requested) if requested else 0,
                key=f'asof_{domain}_{28 if n<=28 else 56}')
            strict = st.sidebar.checkbox('Yêu cầu CALIBRATED (strict)',value=st.query_params.get('strict','0')=='1',key='strict')
            st.session_state._task303_initialized = True
            snapshot = next(s for s in snapshots if s['as_of']==asof)
            st.sidebar.caption('Published mapping: '+', '.join(m for m,d in core.MAPPING.items() if d==domain)+' → '+domain)
            st.sidebar.caption('N≤28: H28 primary · N>28: H56 sensitivity. Exact eligible as-of only.')
            request = core.request_body(meta,snapshot,n,strict)
            body = core.validate_forecast(core.api_json(http,'POST','/forecast',json=request),request,meta)
            core.require(not body.get('provenance',{}).get('test_fixture') and body['interval_status'] in ('EXPLORATORY','UNAVAILABLE'), 'Release không nhận CALIBRATED/test fixture.')
            core.render_result(body,history(ROOT,body))
    except (core.DashboardError,OSError,KeyError,TypeError,ValueError) as exc:
        st.error(f'{exc.code}: {exc}' if isinstance(exc,core.DashboardError) else 'RELEASE_UNAVAILABLE: verified release/config unavailable.')
        st.caption('Không hiển thị forecast thay thế. API có thể cold-start; thử lại sau khoảng một phút. Strict409: tắt strict để dùng point-first.')


if __name__ == '__main__': main()
