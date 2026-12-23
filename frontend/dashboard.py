"""Business-facing UI using the existing, unchanged API and release validators."""
from contextlib import nullcontext
import csv
import io
import math
import os
from pathlib import Path
import re

import httpx
import pandas as pd
import streamlit as st

from app import dashboard as core
from deploy.task303 import dashboard as legacy, release
from frontend import charts, theme

ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    "Forecast Overview": ("forecast", "Forecast enrollment demand by course category."),
    "Data & Insights": ("data", "Understand the data behind the forecast."),
    "Model Performance": ("models", "Explore evaluation results and the limits of each forecast."),
    "Monitoring": ("monitoring", "Check the service, review forecast errors and see alerts that need attention."),
    "Business Planning": ("planning", "Translate enrollment forecasts into staffing, capacity, and marketing decisions."),
}


def date_label(value):
    return pd.Timestamp(value).strftime("%d %b %Y")


def go_to(page):
    st.session_state["page"] = page


def sidebar():
    if "_edforecast_query" not in st.session_state:
        st.session_state["_edforecast_query"] = dict(st.query_params)
    initial = st.session_state["_edforecast_query"]
    slug = initial.get("page", "forecast")
    selected = next((name for name, (path, _) in PAGES.items() if path == slug), "Forecast Overview")
    with st.sidebar:
        theme.brand()
        st.caption("WORKSPACE")
        page = st.radio("Workspace navigation", list(PAGES), index=list(PAGES).index(selected),
                        key="page", label_visibility="collapsed")
        st.divider()
        st.caption("A clearer view of enrollment demand.")
        st.caption("Research workspace · UTC")
    st.query_params["page"] = PAGES[page][0]
    return page


def filters(meta, *, simplified=False):
    initial = st.session_state["_edforecast_query"]
    prior = st.session_state.get("_edforecast_selection")
    first = prior is None
    if first:
        qn = initial.get("horizon", "28")
        domain = initial.get("domain", "STEM")
        if domain not in core.DOMAINS or not re.fullmatch(r"\d+", qn) or not 1 <= int(qn) <= 56 or initial.get("strict", "0") not in ("0", "1"):
            raise core.DashboardError("Invalid forecast selection.", "INVALID_SELECTION")
        prior = dict(domain=domain, horizon=int(qn), as_of=initial.get("as_of"), strict=initial.get("strict", "0") == "1")
    with st.container(border=True, key="filters"):
        category_col, horizon_col, cutoff_col = st.columns([1, 1, 1.3], gap="medium")
        with category_col:
            domain = st.selectbox("Category" if simplified else "Course category", core.DOMAINS, index=core.DOMAINS.index(prior["domain"]), key="category")
        with horizon_col:
            options = [7, 14, 28, 56, "Custom"]
            preset = prior["horizon"] if prior["horizon"] in options else "Custom"
            choice = st.selectbox("Forecast length" if simplified else "Forecast horizon", options, index=options.index(preset), key="horizon_preset",
                                  format_func=lambda value: "Custom duration" if value == "Custom" else f"{value} days")
            n = int(st.number_input("Number of days" if simplified else "Custom horizon (days)", min_value=1, max_value=56, value=prior["horizon"], step=1, key="custom_horizon")) if choice == "Custom" else choice
        snapshots = core.eligible_snapshots(meta, domain, n)
        if not snapshots:
            raise core.DashboardError("No eligible forecast snapshot.", "NO_SNAPSHOTS")
        dates = [row["as_of"] for row in snapshots]
        requested = prior["as_of"]
        if first and requested is not None and requested not in dates:
            raise core.DashboardError("Cutoff date is not eligible.", "INVALID_SELECTION")
        with cutoff_col:
            asof = st.selectbox("Data through" if simplified else "Data cutoff date", dates, index=dates.index(requested) if requested in dates else 0,
                               format_func=date_label, key=f"cutoff_{domain}_{28 if n <= 28 else 56}",
                               help="The last day of input data (UTC). The forecast starts on the next day. Only dates with saved forecasts are available.")
        strict = prior["strict"]
        if simplified:
            st.caption("Choose a category, forecast length and last date of input data. Results update automatically.")
        else:
            with st.expander("Advanced settings", expanded=prior["strict"]):
                strict = st.checkbox("Require calibrated intervals", value=prior["strict"], key="strict")
                st.caption("Off by default. Requiring calibrated intervals can reject a forecast when approved calibration evidence is insufficient.")
    st.session_state["_edforecast_selection"] = dict(domain=domain, horizon=n, as_of=asof, strict=strict)
    st.query_params.update(domain=domain, horizon=str(n), as_of=asof, strict=str(int(strict)))
    return core.request_body(meta, next(row for row in snapshots if row["as_of"] == asof), n, strict)


def forecast_csv(body, weekly=False):
    """Export original response numbers (including null bounds), without rounding."""
    stream = io.StringIO(newline="")
    fields = (["Start Date", "End Date", "Covered Days", "Partial Week"] if weekly else ["Date"])
    fields += ["Expected Enrollments", "Lower Bound", "Upper Bound", "Interval Status", "Units"]
    writer = csv.DictWriter(stream, fieldnames=fields)
    writer.writeheader()
    for row in body["weekly_predictions" if weekly else "predictions"]:
        record = ({"Start Date": row["start_date"], "End Date": row["end_date"], "Covered Days": row["covered_days"], "Partial Week": row["partial"]}
                  if weekly else {"Date": row["date"]})
        record.update({"Expected Enrollments": row["point_sum" if weekly else "point"], "Lower Bound": row["lower"],
                       "Upper Bound": row["upper"], "Interval Status": row["interval_status"],
                       "Units": body["weekly_units" if weekly else "units"]})
        writer.writerow(record)
    return stream.getvalue().encode("utf-8")


def details_table(daily, weekly, is_weekly):
    if is_weekly:
        table = weekly[["start_date", "end_date", "covered_days", "partial", "point_sum", "lower", "upper", "interval_status"]].rename(columns={
            "start_date": "Start date", "end_date": "End date", "covered_days": "Covered days", "partial": "Partial week", "point_sum": "Expected enrollments"})
    else:
        table = daily[["date", "point", "lower", "upper", "interval_status"]].rename(columns={"date": "Date", "point": "Expected enrollments"})
        table["Date"] = table["Date"].dt.strftime("%d %b %Y")
    table = table.copy()
    for key, label in (("lower", "Lower bound"), ("upper", "Upper bound")):
        table[label] = table[key].map(lambda value: "Not available" if pd.isna(value) else str(int(value)))
        table = table.drop(columns=key)
    table["Interval status"] = table.pop("interval_status").str.title()
    return table


def summary_cards(body):
    total = sum(row["point"] for row in body["predictions"])
    first, last = (pd.Timestamp(body["predictions"][i]["date"]) for i in (0, -1))
    cols = st.columns(3, gap="medium")
    with cols[0], st.container(border=True, key="expected_card"):
        st.metric("Expected enrollments", f"{total:,.0f}")
        st.caption(f"Across the next {body['horizon_days']} {'day' if body['horizon_days'] == 1 else 'days'}")
    with cols[1], st.container(border=True, key="average_card"):
        st.metric("Average daily enrollments", f"{total / body['horizon_days']:,.1f}")
        st.caption("Enrollments per day")
    with cols[2], st.container(border=True, key="period_card"):
        period = first.strftime("%d %b") if first == last else f"{first:%d %b} – {last:%d %b}"
        st.metric("Forecast period", period)
        st.caption(str(first.year) if first.year == last.year else f"{first.year} – {last.year}")


def overview(body, history):
    daily, weekly = core.plot_frames(history, body)
    summary_cards(body)
    with st.container(border=True, key="forecast_chart"):
        title, switch = st.columns([3, 1])
        title.subheader("Enrollment trend & forecast")
        with switch:
            mode = st.segmented_control("Chart view", ["Daily", "Weekly"], default="Daily", key="chart_view", label_visibility="collapsed") or "Daily"
        is_weekly = mode == "Weekly"
        chart = charts.weekly_chart(weekly) if is_weekly else charts.daily_chart(history, daily, body["training_cutoff"])
        st.altair_chart(chart, width="stretch")
        if is_weekly:
            caption = f"Week 1 starts on {date_label(weekly.iloc[0]['start_date'])}. Each bar shows the total expected enrollments for that week."
            if weekly.iloc[-1]["partial"]:
                days = int(weekly.iloc[-1]["covered_days"])
                caption += f" The last week includes {days} {'day' if days == 1 else 'days'}."
            st.caption(caption)
        else:
            st.caption("Gray shows past values; blue shows the forecast. The vertical dashed line marks the last day of input data.")
    table_col, download_col = st.columns([3, 1])
    with table_col, st.expander("Forecast details", expanded=False):
        if body["interval_status"] == "EXPLORATORY":
            st.caption("The shaded area and vertical range lines show exploratory estimates of possible enrollments. Actual counts may fall outside these ranges.")
        else:
            st.caption("An estimated range is not available for this forecast.")
        st.dataframe(details_table(daily, weekly, is_weekly), hide_index=True, width="stretch",
                     column_config={"Expected enrollments": st.column_config.NumberColumn(format="%.10f")})
        st.caption("The summary is rounded for readability. Download CSV for the full values; missing ranges are left blank in the file.")
    with download_col:
        st.download_button("Download CSV", forecast_csv(body, is_weekly),
                           file_name=f"enrollment-{body['grouping']['code'].lower().replace(' ', '-')}-{body['training_cutoff']}-{'weekly' if is_weekly else 'daily'}.csv",
                           mime="text/csv", width="stretch", icon=":material/download:")
    st.html('<div class="ef-footer">Data source: OULAD-informed synthetic series.</div>')
    a, b, _ = st.columns([1, 1, 2])
    a.button("View Data & Insights", on_click=go_to, args=("Data & Insights",), width="stretch")
    b.button("View Model Performance", on_click=go_to, args=("Model Performance",), width="stretch")


def show_error(error, *, simplified=False):
    code = getattr(error, "code", "RELEASE_UNAVAILABLE")
    if code == "INSUFFICIENT_CALIBRATION":
        message = ("This saved link requests a calibrated forecast range that is not available. Select Show available forecast to continue."
                   if simplified else "Calibrated intervals are not available for this selection. Turn off the calibrated-interval requirement in Advanced settings to view exploratory results.")
    elif code == "NO_SNAPSHOTS":
        message = "No verified forecast is available for this selection. Choose another category or forecast horizon."
    elif code == "INVALID_SELECTION":
        message = "This forecast selection is not available. Open the app without selection parameters, then choose a verified cutoff date."
    elif code == "API_UNAVAILABLE" or getattr(error, "status", None) in (500, 502, 503, 504):
        message = "The forecast service is temporarily unavailable. Please try again."
    else:
        message = "Verified forecast data could not be loaded. Please contact the project team."
    st.error(message)
    if code == "INSUFFICIENT_CALIBRATION" and simplified:
        if st.button("Show available forecast", key="show_available_forecast"):
            st.session_state["_edforecast_selection"]["strict"] = False
            st.session_state["strict"] = False
            st.query_params["strict"] = "0"
            st.rerun()
    elif code != "INSUFFICIENT_CALIBRATION":
        if st.button("Try again", key="retry_forecast"):
            st.rerun()
    with st.expander("Technical diagnostics", expanded=False):
        safe_code = code if re.fullmatch(r"[A-Z0-9_]{1,64}", str(code)) else "INVALID_RESPONSE"
        st.code(safe_code, language=None)
        st.caption("No substitute or previous forecast is displayed after a failed validation.")


def main(client=None, root=ROOT):
    st.set_page_config(page_title="EdForecast · Enrollment analytics", page_icon="📊", layout="wide", initial_sidebar_state="auto")
    theme.apply_theme()
    page = sidebar()
    simplified = page in ("Forecast Overview", "Model Performance", "Business Planning")
    st.title(page)
    intro = "Explore expected enrollments for your selected category and dates." if page == "Forecast Overview" else PAGES[page][1]
    st.html(f'<p class="ef-intro">{intro}</p>')
    try:
        doc = release.verify(root)
        from frontend import pages
        if page == "Data & Insights":
            pages.data_insights(root, doc)
            return
        if page == "Business Planning":
            from frontend import planning
            planning.show(root, doc)
            return
        url = legacy.api_url(os.environ.get("TASK303_API_URL", ""),
                             os.environ.get("TASK303_ALLOWED_API_ORIGINS", "").split(","), os.environ.get("TASK303_LOCAL") == "1")
        timeout = float(os.environ.get("TASK303_API_TIMEOUT", "75"))
        core.require(math.isfinite(timeout) and 1 <= timeout <= 120, "Invalid API timeout.")
        with (nullcontext(client) if client is not None else httpx.Client(base_url=url, timeout=timeout, trust_env=False, follow_redirects=False)) as http:
            if page == "Monitoring":
                pages.monitoring(root, doc, http, url)
                return
            with st.spinner("Preparing the forecast service. This may take a minute."):
                meta = core.validate_metadata(core.api_json(http, "GET", "/metadata"))
            core.require(meta["data_version"] == doc["data_version"], "API/release data version mismatch.")
            if page == "Model Performance":
                pages.model_performance(root, meta)
                return
            request = filters(meta, simplified=simplified)
            with st.spinner("Loading your verified forecast…"):
                body = core.validate_forecast(core.api_json(http, "POST", "/forecast", json=request), request, meta)
                core.require(not body.get("provenance", {}).get("test_fixture") and body["interval_status"] in ("EXPLORATORY", "UNAVAILABLE"), "Unapproved release response.")
                history = legacy.history(root, body)
            overview(body, history)
    except (core.DashboardError, OSError, KeyError, TypeError, ValueError) as error:
        show_error(error, simplified=simplified)
