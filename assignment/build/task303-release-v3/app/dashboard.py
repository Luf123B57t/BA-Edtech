"""TASK302 Streamlit UI: API forecasts only, bounded immutable local history."""
from __future__ import annotations

from contextlib import nullcontext
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

import altair as alt
import httpx
import pandas as pd
import pyarrow.parquet as pq
import streamlit as st

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
VERSION="TASK302-local-v1"
MAPPING={"AAA":"Social Sciences","BBB":"Social Sciences","GGG":"Social Sciences",
         "CCC":"STEM","DDD":"STEM","EEE":"STEM","FFF":"STEM"}
MAPPING_VERSION="OULAD_2017_TABLE_1"
SOURCE="EXTERNAL_VERIFIED_PAPER_TABLE_1"
DOMAINS=("STEM","Social Sciences")
RANK={"CALIBRATED":0,"EXPLORATORY":1,"UNAVAILABLE":2}
HISTORY="data/features/category-enrollment.parquet"
HISTORY_MANIFEST="reports/features-manifest.json"
ANCHOR=pd.Timestamp("2024-01-01")


class DashboardError(ValueError):
    def __init__(self,message,code="INVALID_RESPONSE",status=None):
        super().__init__(message);self.code=code;self.status=status


def require(ok,message):
    if not ok:raise DashboardError(message)


def sha256(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""):h.update(block)
    return h.hexdigest()


def local_api_url(value):
    u=urlsplit(value)
    require(u.scheme=="http" and u.hostname in ("127.0.0.1","localhost") and u.username is None
        and u.password is None and u.path in ("","/") and not u.query and not u.fragment,"Chỉ hỗ trợ API HTTP loopback local.")
    require(u.port is not None,"API URL phải ghi port local.")
    return value.rstrip("/")


def api_json(client,method,path,**kwargs):
    try:response=client.request(method,path,**kwargs)
    except (httpx.HTTPError,OSError):
        raise DashboardError("Không kết nối được API local. Kiểm tra tiến trình FastAPI và địa chỉ API.","API_UNAVAILABLE") from None
    try:body=response.json()
    except (ValueError,TypeError):raise DashboardError("API trả dữ liệu không phải JSON hợp lệ.") from None
    if response.status_code!=200:
        messages={409:"Yêu cầu chưa đủ điều kiện (409). Nếu strict thiếu calibration, tắt strict để xem point forecasts.",
                  422:"Yêu cầu không hợp lệ (422). Kiểm tra domain, as-of và horizon.",
                  503:"API chưa sẵn sàng hoặc artifact đã thay đổi (503). Kiểm tra /health/ready."}
        code=body.get("error_code","API_ERROR") if isinstance(body,dict) else "API_ERROR"
        raise DashboardError(messages.get(response.status_code,"API trả lỗi; chưa có forecast hợp lệ."),str(code),response.status_code)
    require(isinstance(body,dict),"API response phải là object.")
    return body


def validate_metadata(meta):
    require(meta.get("module_domain_mapping")==MAPPING and meta.get("module_domain_mapping_version")==MAPPING_VERSION
        and meta.get("published_domain_source")==SOURCE,"Mapping/version/source của API không khớp published Table1 (7/7).")
    require(bool(re.fullmatch(r"[a-f0-9]{64}",str(meta.get("data_version","")))),"API data version thiếu SHA-256 hợp lệ.")
    require(isinstance(meta.get("generator_version"),str) and bool(meta["generator_version"]),"Thiếu generator version.")
    rows=meta.get("snapshots");require(isinstance(rows,list) and bool(rows),"API chưa có eligible snapshots.")
    keys=set()
    for row in rows:
        require(row.get("protocol") in ("H28","H56") and row.get("published_domain") in DOMAINS,"Snapshot scope không hợp lệ.")
        date=row.get("as_of");require(isinstance(date,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",date),"Snapshot date không hợp lệ.")
        try:pd.Timestamp(date)
        except ValueError:raise DashboardError("Snapshot date không tồn tại.") from None
        require(row.get("training_cutoff")==date and row.get("supported_days")==int(row["protocol"][1:])
            and isinstance(row.get("model_version"),str) and bool(row["model_version"]),"Snapshot cutoff/model version không hợp lệ.")
        key=(row["protocol"],date,row["published_domain"]);require(key not in keys,"Duplicate snapshot key.");keys.add(key)
    return meta


def eligible_snapshots(meta,domain,n):
    require(domain in DOMAINS and type(n) is int and 1<=n<=56,"Domain hoặc horizon không hợp lệ.")
    protocol="H28" if n<=28 else "H56"
    return sorted([r for r in meta["snapshots"] if r["published_domain"]==domain and r["protocol"]==protocol],key=lambda r:r["as_of"],reverse=True)


def request_body(meta,snapshot,n,strict=False):
    require(snapshot in eligible_snapshots(meta,snapshot["published_domain"],n),"As-of không thuộc eligible protocol.")
    return dict(scenario_id="SIM_42_MAIN",grouping=dict(level="published_domain",code=snapshot["published_domain"]),
        as_of=snapshot["as_of"],horizon_days=n,interval_mode="require_calibrated" if strict else "prefer_calibrated",
        expected_model_version=snapshot["model_version"],expected_data_version=meta["data_version"],expected_mapping_version=MAPPING_VERSION)


def number(value):return type(value) in (int,float) and math.isfinite(value) and value>=0


def validate_band(row,point):
    status=row.get("interval_status");require(status in RANK,"Interval status không hợp lệ.")
    lo,hi=row.get("lower"),row.get("upper")
    if status=="UNAVAILABLE":require(lo is None and hi is None and row.get("interval_method") is None,"UNAVAILABLE phải có null bounds/method.")
    else:require(type(lo) is int and type(hi) is int and 0<=lo<=point<=hi and bool(row.get("interval_method")),"Interval bounds không hợp lệ.")
    require(row.get("interval_level")==(.9 if status=="CALIBRATED" else None),"Interval level không khớp status.")


def validate_forecast(body,request,meta):
    n=request["horizon_days"];date=pd.Timestamp(request["as_of"]);cat=request["grouping"]["code"]
    require(body.get("scenario_id")=="SIM_42_MAIN" and body.get("grouping")==request["grouping"]
        and body.get("horizon_days")==n and body.get("protocol")==("H28" if n<=28 else "H56"),"Forecast scope/horizon không khớp request.")
    try:stamp=pd.Timestamp(body["as_of"])
    except (KeyError,ValueError):raise DashboardError("Forecast thiếu as-of hợp lệ.") from None
    require(stamp.tzinfo is not None and stamp.utcoffset()==pd.Timedelta(0)
        and stamp.tz_localize(None).normalize()==date and body.get("training_cutoff")==request["as_of"],"Future/backdated model cutoff.")
    for key,expected in (("model_version",request["expected_model_version"]),("data_version",meta["data_version"]),
                         ("module_domain_mapping_version",MAPPING_VERSION),("generator_version",meta["generator_version"])):
        require(body.get(key)==expected,"Forecast/API versions đã thay đổi; làm mới metadata.")
    provenance=body.get("provenance",{})
    require(provenance.get("target")=="SYNTHETIC" and provenance.get("published_domain_source")==SOURCE
        and set(provenance.get("published_domain_members",[]))=={m for m,d in MAPPING.items() if d==cat},"Thiếu hoặc sai synthetic/domain provenance.")
    points=body.get("predictions");require(isinstance(points,list) and len(points)==n,"Không đủ đúng N forecasts.")
    for d,row in enumerate(points,1):
        require(row.get("horizon_day")==d and row.get("date")==(date+pd.Timedelta(days=d)).date().isoformat()
            and number(row.get("point")) and "actual" not in row,"Forecast date/order/value hoặc future actual không hợp lệ.")
        validate_band(row,row["point"])
        evidence=row.get("calibration_evidence",{});end=evidence.get("calibration_max_label")
        require(end is None or (type(end) is int and end<=int((date-ANCHOR).days)),"Future calibration leakage.")
    status=max((p["interval_status"] for p in points),key=RANK.__getitem__)
    require(body.get("interval_status")==status and body.get("interval_level")==(.9 if status=="CALIBRATED" else None),"Header interval status/level sai.")
    weeks=body.get("weekly_predictions");require(isinstance(weeks,list) and len(weeks)==math.ceil(n/7),"Thiếu weekly rows.")
    for i,row in enumerate(weeks):
        group=points[7*i:7*i+7];expected=sum(p["point"] for p in group)
        require(row.get("start_date")==group[0]["date"] and row.get("end_date")==group[-1]["date"]
            and row.get("covered_days")==len(group) and row.get("partial")== (len(group)<7)
            and number(row.get("point_sum")) and math.isclose(row["point_sum"],expected,rel_tol=1e-12,abs_tol=1e-10),"Weekly dates/count/sum không reconcile với daily API values.")
        validate_band(row,row["point_sum"])
        if row["partial"]:require(row["interval_status"]=="UNAVAILABLE","Partial week không có aggregate interval support.")
    require(isinstance(body.get("warnings"),list) and bool(body["warnings"]),"Thiếu synthetic/uncertainty warnings.")
    return body


def load_history(root,body,days=90):
    """Read target ONLY in selected mature category prefix; never future labels."""
    root=Path(root);path=root/HISTORY;manifest=json.loads((root/HISTORY_MANIFEST).read_text())
    require(manifest["output_sha256"]==body["data_version"]==sha256(path),"Historical data SHA không khớp API version.")
    cutoff=pd.Timestamp(body["training_cutoff"]);o=int((cutoff-ANCHOR).days);cat=body["grouping"]["code"]
    require(cat in DOMAINS and cutoff==pd.Timestamp(body["as_of"]).tz_localize(None).normalize(),"Historical cutoff sai.")
    frame=pq.read_table(path,columns=["scenario_id","published_domain","date","time_index","category_enrollments"],
        filters=[("scenario_id","=","SIM_42_MAIN"),("published_domain","=",cat),
                 ("time_index",">=",max(0,o-days+1)),("time_index","<=",o)]).to_pandas().sort_values("date").reset_index(drop=True)
    require(not frame.empty and len(frame)==min(days,o+1) and frame.time_index.tolist()==list(range(max(0,o-days+1),o+1)),"Historical gap/duplicate window.")
    require(frame.date.max()==cutoff and frame.date.le(cutoff).all() and frame.published_domain.eq(cat).all()
        and frame.scenario_id.eq("SIM_42_MAIN").all() and frame.date.eq(ANCHOR+pd.to_timedelta(frame.time_index,unit="D")).all(),"History vượt as-of hoặc sai category.")
    values=frame.category_enrollments
    require(values.notna().all() and values.ge(0).all() and values.eq(values.round()).all(),"Historical counts không hợp lệ.")
    frame.attrs=dict(source=HISTORY,sha256=body["data_version"],semantic_label_read_max_index=o,provenance="SYNTHETIC_CATEGORY_DERIVED")
    return frame


def plot_frames(history,body):
    cutoff=pd.Timestamp(body["training_cutoff"])
    require(not history.empty and history.date.le(cutoff).all() and history.date.max()==cutoff,"History/forecast boundary sai.")
    daily=pd.DataFrame(body["predictions"]);daily["date"]=pd.to_datetime(daily.date)
    require(daily.date.min()>cutoff,"Forecast overlap historical labels.")
    # New detail group after a missing/status change: never bridge absent bounds.
    segment=0;last=None;segments=[]
    for row in body["predictions"]:
        if row["interval_status"]!=last or row["lower"] is None:segment+=1
        segments.append(segment);last=row["interval_status"]
    daily["band_segment"]=segments
    weekly=pd.DataFrame(body["weekly_predictions"])
    return daily,weekly


def daily_chart(history,daily,cutoff):
    hist=history.rename(columns={"category_enrollments":"enrollments"})[["date","enrollments"]].copy();hist["series"]="Lịch sử mô phỏng"
    future=daily[["date","point"]].rename(columns={"point":"enrollments"});future["series"]="ML forecast"
    lines=alt.Chart(pd.concat([hist,future],ignore_index=True)).mark_line(strokeWidth=2).encode(
        x=alt.X("date:T",title="Ngày lịch mô phỏng"),y=alt.Y("enrollments:Q",title="Registrations / category / day"),
        color=alt.Color("series:N",scale=alt.Scale(domain=["Lịch sử mô phỏng","ML forecast"],range=["#1d4ed8","#c2410c"])),
        tooltip=["date:T","series:N",alt.Tooltip("enrollments:Q",format=".3f")])
    valid=daily.loc[daily.lower.notna() & daily.upper.notna()].copy()
    area=alt.Chart(valid).mark_area(opacity=.20,color="#f97316").encode(x="date:T",y="lower:Q",y2="upper:Q",detail="band_segment:N",tooltip=["date:T","lower:Q","upper:Q","interval_status:N"])
    rule=alt.Chart(pd.DataFrame({"cutoff":[pd.Timestamp(cutoff)]})).mark_rule(strokeDash=[5,4],color="#475569").encode(x="cutoff:T")
    layers = [area, lines, rule]
    if len(daily) == 1:
        # A single value needs a visible mark; use only API-supplied bounds.
        single_bounds = alt.Chart(valid).mark_rule(
            color="#f97316", strokeWidth=4, opacity=.5
        ).encode(x="date:T", y="lower:Q", y2="upper:Q")
        single_point = alt.Chart(future).mark_point(
            color="#c2410c", filled=True, size=65
        ).encode(x="date:T", y="enrollments:Q",
                 tooltip=["date:T", alt.Tooltip("enrollments:Q", format=".3f")])
        layers.extend([single_bounds, single_point])
    return alt.layer(*layers).properties(height=340)


def weekly_chart(weekly):
    frame=weekly.copy();frame["week"]=list(range(1,len(frame)+1))
    bars=alt.Chart(frame).mark_bar(color="#c2410c",opacity=.8).encode(x=alt.X("week:O",title="Block 7 ngày sau as-of"),y=alt.Y("point_sum:Q",title="Registrations / covered window"),tooltip=["start_date:N","end_date:N","covered_days:Q","partial:N","point_sum:Q","interval_status:N"])
    valid=frame.loc[frame.lower.notna() & frame.upper.notna()]
    bounds=alt.Chart(valid).mark_rule(color="#0f172a",strokeWidth=3).encode(x="week:O",y="lower:Q",y2="upper:Q")
    return alt.layer(bars,bounds).properties(height=230)


def render_result(body,history):
    fixture=bool(body.get("provenance",{}).get("test_fixture"))
    if fixture:st.error("TEST FIXTURE — Chỉ kiểm thử giao diện. Không phải dự báo CALIBRATED thực tế.")
    state=body["interval_status"]
    if state=="EXPLORATORY":st.warning("EXPLORATORY — Khoảng từ residuals đã lưu; chưa calibrated và không bảo đảm coverage 90%.")
    elif state=="UNAVAILABLE":st.info("UNAVAILABLE — Vẫn có point forecasts; không vẽ band ở những ngày không có interval support.")
    else:st.info("CALIBRATED — Trạng thái do API cung cấp theo eligibility; không phải bảo đảm coverage thực tế.")
    if not fixture:st.caption("Actual intervals hiện là EXPLORATORY hoặc UNAVAILABLE. H28 chỉ có 2 test origins, H56 có 1; không đủ coverage CI đáng tin cậy.")
    left,middle,right=st.columns(3)
    left.metric("Ngày dự báo",body["horizon_days"]);middle.metric("Tổng point registrations",f"{sum(p['point'] for p in body['predictions']):,.2f}");right.metric("Interval status",state)
    st.caption(f"As-of (UTC EOD): {body['as_of']} · Training cutoff: {body['training_cutoff']} · {body['protocol']}")
    st.caption(f"Model version: {body['model_version']}")
    st.caption(f"Data version: {body['data_version']} · Generator: {body['generator_version']} · Mapping: {body['module_domain_mapping_version']}")
    st.caption("Provenance: SYNTHETIC target · DERIVED ML/category · ASSUMED calendar/interval target · EXTERNAL_VERIFIED_PAPER_TABLE_1 domains.")
    daily,weekly=plot_frames(history,body)
    st.subheader("Lịch sử và dự báo daily")
    st.altair_chart(daily_chart(history,daily,body["training_cutoff"]),width="stretch")
    st.caption("Đường xanh: 90 ngày lịch sử mô phỏng đến as-of. Đường cam: forecasts từ API. Vạch đứt: cutoff; vùng cam chỉ khi API cung cấp bounds.")
    st.subheader("Tổng hợp 7 ngày")
    st.altair_chart(weekly_chart(weekly),width="stretch")
    st.dataframe(weekly[["start_date","end_date","covered_days","partial","point_sum","lower","upper","interval_status"]],hide_index=True,width="stretch")
    st.caption("Partial week chỉ cộng point trong covered_days; null bounds khi chưa có aggregate support. Không prorate staffing hoặc cộng marginal bands.")
    with st.expander("Daily forecasts và calibration evidence",expanded=False):
        st.dataframe(daily[["date","horizon_day","point","lower","upper","interval_status"]],hide_index=True,width="stretch")
        st.json(body["calibration_evidence"])
        st.write("Warnings từ API:");st.code("\n".join(body["warnings"]))


def main(client=None,history_loader=load_history):
    st.set_page_config(page_title="Synthetic Enrollment • Local",layout="wide")
    st.title("Synthetic Enrollment Forecast")
    st.caption("LOCAL INTERNAL · Dữ liệu mô phỏng, không phải nhu cầu ghi danh thực tế của OULAD.")
    try:
        url=local_api_url(os.environ.get("TASK302_API_URL","http://127.0.0.1:8000"))
        with (nullcontext(client) if client is not None else httpx.Client(base_url=url,timeout=5,trust_env=False)) as http:
            meta=validate_metadata(api_json(http,"GET","/metadata"))
            first=not st.session_state.get("_task302_initialized",False)
            qdomain=st.query_params.get("domain","STEM") if first else "STEM"
            qn=st.query_params.get("horizon","28") if first else "28"
            require(qdomain in DOMAINS and re.fullmatch(r"\d+",qn) is not None and 1<=int(qn)<=56,"Query domain/horizon không hợp lệ.")
            st.sidebar.header("Chọn forecast")
            st.sidebar.caption(f"API local: {url}")
            domain=st.sidebar.selectbox("Published domain",DOMAINS,index=DOMAINS.index(qdomain),key="domain")
            n=st.sidebar.slider("Horizon N (ngày)",1,56,int(qn),key="horizon")
            snapshots=eligible_snapshots(meta,domain,n);require(bool(snapshots),"API chưa có snapshot cho domain/protocol đã chọn.")
            dates=[r["as_of"] for r in snapshots]
            requested=st.query_params.get("as_of") if first else None
            require(requested is None or requested in dates,"Query as_of không thuộc eligible snapshots của API.")
            asof=st.sidebar.selectbox("As-of (UTC end-of-day)",dates,index=dates.index(requested) if requested else 0,key=f"asof_{domain}_{28 if n<=28 else 56}")
            strict=st.sidebar.checkbox("Yêu cầu CALIBRATED (strict)",value=st.query_params.get("strict","0")=="1",key="strict")
            st.session_state._task302_initialized=True
            snapshot=next(r for r in snapshots if r["as_of"]==asof)
            members=[m for m,d in MAPPING.items() if d==domain]
            st.sidebar.caption("Published mapping: "+", ".join(members)+" → "+domain)
            st.sidebar.caption("N≤28: H28 primary · N>28: H56 sensitivity. Chỉ exact eligible as-of; không đổi recipe.")
            request=request_body(meta,snapshot,n,strict)
            body=validate_forecast(api_json(http,"POST","/forecast",json=request),request,meta)
            history=history_loader(ROOT,body)
            render_result(body,history)
    except (DashboardError,OSError,KeyError,TypeError,ValueError) as error:
        if isinstance(error,DashboardError):st.error(f"{error.code}: {error}")
        else:st.error("Dữ liệu hoặc contract chưa hợp lệ; không hiển thị forecast thay thế.")
        st.caption("Kiểm tra FastAPI /health/ready và /docs. Strict409: tắt strict nếu muốn point-first. Không dùng forecast cũ hoặc tự tạo values/bands.")


if __name__=="__main__":main()
