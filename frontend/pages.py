"""Read-only research views. All results come from saved, pinned artifacts."""
from datetime import datetime, timezone

import altair as alt
import pandas as pd
import streamlit as st

from app import dashboard as core
from frontend import artifacts, charts

MODEL_NAMES = {
    "HistGradientBoostingRegressor_fixed_seed42": "Histogram gradient boosting",
    "ETS_ANN_SES_FIXED_ALPHA_0.2": "Exponential smoothing (α = 0.2)",
    "naive": "Naive baseline",
    "seasonal_naive_7": "Seasonal naive (7 days)",
}

MODEL_DESCRIPTIONS = {
    "HistGradientBoostingRegressor_fixed_seed42": "Learns patterns from calendar information and past enrollments.",
    "ETS_ANN_SES_FIXED_ALPHA_0.2": "Smooths past counts, giving more weight to recent days.",
    "naive": "Uses the latest daily count for every forecast day.",
    "seasonal_naive_7": "Repeats the latest 7-day enrollment pattern.",
}


def report_links(*items):
    st.markdown(" · ".join(artifacts.report_link(label, path) for label, path in items))


def unavailable():
    st.info("Results are not available in this deployment.")


def data_insights(root, doc):
    a, b = st.columns(2, gap="medium")
    with a, st.container(border=True):
        st.caption("ORIGINAL DATASET")
        st.subheader("Open University Learning Analytics Dataset")
        st.write("OULAD historical registration records inform aggregate enrollment patterns. Source dates use relative course days; they are separate from the simulation calendar.")
        st.markdown("[Dataset & DOI](https://doi.org/10.24432/C5KK69) · [Research paper](https://doi.org/10.1038/sdata.2017.171) · [Kaggle mirror](https://www.kaggle.com/datasets/anlgrbz/student-demographics-online-education-dataoulad)")
        st.caption("Kuzilek, Hlosta & Zdrahal (2017) · CC BY 4.0. The exact local raw mirror/version has not been verified against upstream.")
    with b, st.container(border=True):
        st.caption("FORECAST INPUT")
        st.subheader("Synthetic enrollment series")
        st.write("A simulation combines historical aggregate patterns with assumed trend, weekly seasonality, academic-calendar effects, campaign schedules and random count noise.")
        st.caption("Synthetic dates and campaign effects are scenario assumptions. They are not observed OULAD demand or measured marketing effects.")
        st.markdown("[License: CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)")
    st.subheader("From source records to forecast")
    st.html('<div class="ef-lineage">OULAD records <span>→</span> Aggregate patterns <span>→</span> Synthetic generation <span>→</span> Cleaning <span>→</span> Features <span>→</span> Chronological backtesting <span>→</span> Frozen forecasts</div>')
    try:
        features = artifacts.document(root, "features")
        simulation = artifacts.document(root, "simulation")
        if features["output_sha256"] != doc["data_version"]:
            raise artifacts.ReportUnavailable("Data version mismatch.")
    except artifacts.ReportUnavailable:
        unavailable()
        return
    st.subheader("Research dataset at a glance")
    cols = st.columns(3)
    for col, label, value, caption in [
        (cols[0], "Category-day records", f"{features['rows']:,}", "Full research series, not the chart window"),
        (cols[1], "Course categories", str(len(features["members"])), "STEM and Social Sciences"),
        (cols[2], "Simulation period", f"{simulation['start_date'][:4]} – {simulation['end_date'][:4]}", f"{simulation['start_date']} to {simulation['end_date']}")]:
        with col, st.container(border=True):
            st.metric(label, value)
            st.caption(caption)
    st.subheader("Explore enrollment patterns")
    tabs = st.tabs(["Enrollment trends", "Weekly seasonality", "Decomposition", "Category comparison"])
    for tab, key, caption in zip(tabs, ["trend", "seasonality", "decomposition", "comparison"], [
        "Top: daily simulated enrollments and their 28-day average. Bottom: historical registrations by weeks before or after course start.",
        "Compare weekday averages on the left and weekly totals in the middle. The right panel checks for a repeating 7-day pattern in the simulated data.",
        "From top to bottom: simulated enrollments, the long-term trend, the repeating weekly pattern, and the remaining fluctuations.",
        "Top left: simulated enrollment trends per course. Top right: the spread of historical registrations per course run. Bottom: individual modules, with different periods for historical and simulated totals."]):
        with tab:
            try:
                st.image(artifacts.read(root, key), caption=caption, width="stretch")
            except artifacts.ReportUnavailable:
                unavailable()
    a, b = st.columns(2)
    with a, st.container(border=True):
        st.subheader("Cleaning & missing records")
        st.markdown(
            "- Recorded zeros stay distinct from unknown days.\n"
            "- Undated registrations are kept separately.\n"
            "- Unknown records are not filled with zeros.\n"
            "- Unusual spikes are retained for review."
        )
    with b, st.container(border=True):
        st.subheader("Forecast inputs & testing")
        st.markdown(
            "- Calendar: weekdays and planned events.\n"
            "- Past counts: 1, 7, 14 and 28 days earlier.\n"
            "- Moving averages use past days only.\n"
            "- Models and data preparation use training history only.\n"
            "- Testing follows training in date order; future counts stay hidden."
        )
    st.subheader("Data dictionary")
    st.caption("Search the fields used in this dashboard to see what each value means.")
    descriptions = {
        "scenario_id": ("Scenario", "SIM_42_MAIN", "Identifies the fixed synthetic scenario."),
        "published_domain": ("Category", "STEM / Social Sciences", "Paper Table 1 mapping; one domain per module."),
        "date": ("Day", f"{simulation['start_date']} to {simulation['end_date']}", "Synthetic calendar date, not an observed OU date."),
        "category_enrollments": ("Enrollments / category / day", "Integer ≥ 0", "Sum of module-level simulated enrollment counts."),
        "member_count": ("Modules / category", "STEM: 4; Social Sciences: 3", "Published category membership, not a predictor."),
        "event_known_at": ("UTC timestamp", "At or before the forecast origin", "Availability of the assumed event schedule."),
        "time_index": ("Days from anchor", "0–1095", "Day offset from 01 Jan 2024."),
        "provenance": ("Source label", "SYNTHETIC_CATEGORY_DERIVED", "Distinguishes simulated targets from observed records."),
        "published_domain_source": ("Source reference", core.SOURCE, "OULAD research paper, Table 1."),
        "module_domain_mapping_version": ("Version", core.MAPPING_VERSION, "Exact category mapping version."),
    }
    for field in ("semester_start_flag", "semester_end_flag", "holiday_flag", "campaign_flag"):
        descriptions[field] = ("Calendar indicator", "True / False", "Assumed synthetic schedule known at the forecast origin.")
    rows = []
    for field, dtype in features["schema"].items():
        unit, valid_range, logic = descriptions[field]
        rows.append({"Column": field, "Data type": dtype, "Unit": unit, "Valid range": valid_range, "Logic / assumption": logic})
    dictionary = pd.DataFrame(rows)
    search = st.text_input("Search data dictionary", placeholder="Search a field or description…")
    if search:
        dictionary = dictionary.loc[dictionary.astype(str).apply(lambda column: column.str.contains(search, case=False, regex=False)).any(axis=1)]
    st.dataframe(dictionary, hide_index=True, width="stretch")


def model_performance(root, meta):
    forecast = st.session_state.get("_edforecast_selection", st.session_state.get("_edforecast_query", {}))
    prior_filters = st.session_state.get("_edforecast_evaluation", {})
    default_domain = prior_filters.get("domain", forecast.get("domain", "STEM"))
    default_length = prior_filters.get("length", 28 if int(forecast.get("horizon", 28)) <= 28 else 56)
    with st.container(border=True):
        a, b = st.columns(2)
        with a:
            domain = st.selectbox("Category", core.DOMAINS, index=core.DOMAINS.index(default_domain) if default_domain in core.DOMAINS else 0, key="evaluation_category")
        with b:
            length = st.selectbox("Test length", [28, 56], index=[28, 56].index(default_length), format_func=lambda days: f"{days} days", key="evaluation_length")
    protocol = f"H{length}"
    try:
        comparison, origins = artifacts.metrics(root, protocol, domain)
        def period_label(origin):
            if origin is None:
                return "All saved tests"
            start = core.ANCHOR + pd.Timedelta(days=origin + 1)
            end = core.ANCHOR + pd.Timedelta(days=origin + length)
            return f"{start:%d %b %Y} – {end:%d %b %Y}"
        period_options = [None, *origins]
        prior_period = prior_filters.get("origin")
        period = st.selectbox("Test period", period_options, index=period_options.index(prior_period) if prior_period in period_options else 0,
                              format_func=period_label, key=f"evaluation_period_{protocol}")
        st.session_state["_edforecast_evaluation"] = dict(domain=domain, length=length, origin=period)
        st.caption("Choose a test period to update the scores. Only periods with saved evaluation results are listed.")
        if period is not None:
            comparison, origins = artifacts.metrics(root, protocol, domain, period)
        options = [model for model in MODEL_NAMES if model in set(comparison.model)]
        if not options:
            raise artifacts.ReportUnavailable("Model evaluation unavailable.")
    except artifacts.ReportUnavailable:
        unavailable()
        return
    served_model = meta.get("selected_model")
    prior = st.session_state.get("_edforecast_review_model", served_model)
    with st.container(border=True):
        selected_model = st.selectbox("Model to review", options,
                                      index=options.index(prior) if prior in options else 0,
                                      format_func=MODEL_NAMES.get, key="review_model")
        st.session_state["_edforecast_review_model"] = selected_model
        st.write(MODEL_DESCRIPTIONS[selected_model])
        st.caption(f"This selection updates the evaluation below. Forecast Overview uses {MODEL_NAMES.get(served_model, 'the saved forecast model')}.")
    selected = comparison.loc[comparison.model == selected_model]
    start = (core.ANCHOR + pd.Timedelta(days=min(origins) + 1)).strftime("%d %b %Y")
    end = (core.ANCHOR + pd.Timedelta(days=max(origins) + length)).strftime("%d %b %Y")
    st.subheader("Evaluation results")
    st.caption(f"{domain} · {len(origins)} {'test' if len(origins) == 1 else 'tests'} of {length} days · {start} – {end}")
    st.caption("Scores and model comparisons below use the selected test period.")
    row = selected.iloc[0]
    cols = st.columns(3)
    for col, label, value, help_text in [
        (cols[0], "MAE", f"{row.mae:,.2f}", "Average daily error · enrollments/day"),
        (cols[1], "RMSE", f"{row.rmse:,.2f}", "Emphasizes larger daily errors · enrollments/day"),
        (cols[2], "MAPE", f"{row.mape:,.2f}%" if pd.notna(row.mape) and row.mape_status == "VALID" else "Not available", "Average percentage error · days with enrollments")]:
        with col, st.container(border=True):
            st.metric(label, value)
            st.caption(help_text)
    st.caption(f"Compared with {int(row.n_pairs)} days of simulated counts. MAPE uses {int(row.n_positive)} days with enrollments; low daily counts can make percentage errors large.")
    with st.container(border=True):
        st.subheader("Compare evaluated models")
        comparison["Model"] = comparison.model.map(lambda model: MODEL_NAMES.get(model, model))
        chart = alt.Chart(comparison).mark_bar(cornerRadiusEnd=3).encode(
            x=alt.X("mae:Q", title="Mean absolute error (enrollments/day)"),
            y=alt.Y("Model:N", sort="x", title=None, axis=alt.Axis(labelLimit=250)),
            color=alt.condition(alt.datum.model == selected_model, alt.value(charts.BLUE), alt.value("#cbd5e1")),
            tooltip=["Model:N", alt.Tooltip("mae:Q", title="MAE", format=".4f"), alt.Tooltip("rmse:Q", title="RMSE", format=".4f")])
        st.altair_chart(charts.finish(chart, 180), width="stretch")
        st.dataframe(comparison[["Model", "mae", "rmse", "mape", "n_pairs"]].rename(columns={"mae": "MAE", "rmse": "RMSE", "mape": "MAPE (%)", "n_pairs": "Matched pairs"}), hide_index=True, width="stretch")
        st.caption("Blue highlights your selected model. Lower error is better. Only a few test periods are available.")
    with st.expander("Test dates", expanded=False):
        rows = []
        for origin in origins:
            cutoff = core.ANCHOR + pd.Timedelta(days=origin)
            rows.append({"Data through (UTC)": cutoff.date().isoformat(), "Test from": (cutoff + pd.Timedelta(days=1)).date().isoformat(),
                         "Test to": (cutoff + pd.Timedelta(days=length)).date().isoformat(), "Days": length})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        st.caption("Each test uses earlier data to predict later days. The 56-day test checks a longer forecast period.")
    st.subheader("Understanding forecast ranges")
    a, b = st.columns(2)
    with a, st.container(border=True):
        st.subheader("Reading the chart")
        st.markdown(
            "- **Expected count:** the model's estimate.\n"
            "- **Range:** the lower and upper estimates around it.\n"
            "- **Wider range:** more uncertainty."
        )
    with b, st.container(border=True):
        st.subheader("Using the range")
        st.markdown(
            "- Allow a buffer when planning capacity.\n"
            "- Actual counts can fall outside the range.\n"
            "- Review forecasts as new counts arrive."
        )
    if selected_model != served_model:
        st.info("This demo has evaluation scores for this model, but no forecast ranges to display.")
    else:
        st.info("Open Forecast Overview to see the expected counts and available ranges for a forecast date. These exploratory ranges are based on past forecast errors.")
        from frontend.dashboard import go_to
        st.button("Open Forecast Overview", on_click=go_to, args=("Forecast Overview",))


def monitoring(root, doc, client, url):
    with st.container(border=True):
        st.subheader("Service status")
        try:
            with st.spinner("Checking service readiness…"):
                health = core.api_json(client, "GET", "/health/ready")
                core.require(health.get("status") == "READY", "Invalid readiness response.")
            st.success("Ready · The forecast service is responding.")
        except core.DashboardError:
            st.warning("The forecast service is temporarily unavailable. Please try again.")
        checked_at = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M:%S UTC")
        st.caption(f"Last checked: {checked_at}. This status confirms that the service can respond.")
        if st.button("Check again", key="check_service"):
            st.rerun()
    st.subheader("Model quality")
    st.caption("Demo replay · Forecasts compared with simulated enrollment counts. No live enrollment feed is connected.")
    try:
        report = artifacts.document(root, "monitoring")
        inputs = report["inputs"]
        archive_sha = next(item["sha256"] for item in doc["files"] if item["path"] == "data/responses.zip")
        if inputs.get("data/responses.zip") != archive_sha or inputs.get("assignment/data/features/category-enrollment.parquet") != doc["data_version"] or report["label"] != "SIMULATED REPLAY":
            raise artifacts.ReportUnavailable("Monitoring source mismatch.")
    except artifacts.ReportUnavailable:
        st.info("Monitoring results are not available in this deployment.")
        return
    policy = report["policy"]
    domain = st.selectbox("Category", core.DOMAINS, key="monitoring_category")
    windows = pd.DataFrame([row for row in report["windows"] if row["series_id"] == domain])
    last = windows.iloc[-1]
    from frontend.dashboard import date_label
    st.caption(f"Latest period: {date_label(last.window_start)} – {date_label(last.window_end)} · Replay checked through {date_label(last.watermark)}")
    cols = st.columns(3)
    for col, label, value, explanation in [(cols[0], "MAE", f"{last.mae:.2f}" if pd.notna(last.mae) else "Not available", "Average daily error · enrollments/day"),
                              (cols[1], "MAPE", f"{last.mape_pct:.2f}%" if pd.notna(last.mape_pct) else "Not available", "Average percentage error · days with enrollments"),
                              (cols[2], "Days compared", str(int(last.n_pairs)), "Days with a forecast and a simulated count")]:
        with col, st.container(border=True):
            st.metric(label, value)
            st.caption(explanation)
    st.subheader("Alerts to review")
    alerts = []
    for alert in report["alerts"]:
        if alert["series_id"] == domain:
            unit = "%" if alert["metric"] == "mape" else " enrollments/day"
            alerts.append({"Detected (UTC)": date_label(alert["watermark"]),
                           "Alert": f"{alert['metric'].upper()} above threshold",
                           "Recorded error": f"{alert['value']:.2f}{unit}",
                           "Alert threshold": f"{alert['threshold']:.2f}{unit}"})
    st.caption(f"{len(alerts)} recorded {'alert' if len(alerts) == 1 else 'alerts'} across the {domain} demo replay.")
    if alerts:
        st.dataframe(pd.DataFrame(alerts), hide_index=True, width="stretch")
        st.write("**Next step:** review the affected dates and input data, then decide whether the model needs updating.")
    else:
        st.info("No alerts in this replay period.")
    st.subheader("Quality over time")
    tabs = st.tabs(["Error trend", "Forecast vs. observed"])
    with tabs[0]:
        data = windows.copy()
        data["date"] = pd.to_datetime(data.watermark, utc=True)
        a, b = st.columns(2)
        for col, field, label in [(a, "mae", "MAE (enrollments/day)"), (b, "mape_pct", "MAPE (%)")]:
            with col:
                st.subheader(label)
                chart = alt.Chart(data).mark_line(color=charts.BLUE).encode(
                    x=alt.X("date:T", title="Review date (UTC)", scale=alt.Scale(type="utc")), y=alt.Y(f"{field}:Q", title=label),
                    tooltip=[alt.Tooltip("watermark:N", title="Review time (UTC)"), alt.Tooltip(f"{field}:Q", title=label, format=".3f"), alt.Tooltip("n_pairs:Q", title="Days compared")])
                st.altair_chart(charts.finish(chart, 220), width="stretch")
        st.caption(f"Lower error is better. Each review uses up to {policy['rolling_days']} recent days. Gaps mean no counts had arrived yet; MAPE uses days with enrollments only.")
    with tabs[1]:
        rows = []
        for pair in report["pairs"]:
            if pair["forecast"]["series_id"] == domain:
                for series, value in [("Forecast", pair["forecast"]["predicted"]), ("Simulated counts", pair["actual"]["actual"])]:
                    rows.append(dict(date=pd.Timestamp(pair["forecast"]["target_date"]), series=series, enrollments=value))
        chart = alt.Chart(pd.DataFrame(rows)).mark_line(strokeWidth=2).encode(
            x=alt.X("date:T", title="Target date (UTC)"), y=alt.Y("enrollments:Q", title="Enrollments"),
            color=alt.Color("series:N", scale=alt.Scale(domain=["Simulated counts", "Forecast"], range=[charts.SLATE, charts.BLUE])),
            strokeDash=alt.StrokeDash("series:N", legend=None),
            tooltip=[alt.Tooltip("date:T", title="Date"), alt.Tooltip("series:N", title="Series"), alt.Tooltip("enrollments:Q", title="Enrollments", format=".3f")])
        st.altair_chart(charts.finish(chart), width="stretch")
        st.caption("Blue shows the forecast; gray shows simulated counts. A larger gap means a larger forecast error. Count arrival times were simulated.")
    with st.expander("How alerts work", expanded=False):
        st.markdown(
            f"- Compare at least **{policy['min_error_pairs']} days** with available counts.\n"
            f"- Flag errors above **{policy['relative_threshold']} × the category reference** for **{policy['consecutive_windows']} consecutive reviews**.\n"
            f"- Percentage-error checks need enrollments on at least **{policy['min_mape_coverage']:.0%}** of compared days.\n"
            "- Alerts prompt a review. Retraining requires a separate decision."
        )
        st.caption(f"If the reference is near zero, fixed limits apply: MAE {policy['absolute_mae_threshold']} enrollments/day or MAPE {policy['absolute_mape_threshold_pct']}%.")
        if pd.isna(last.psi):
            st.caption(f"Data changes (drift): not enough data to check. There are {int(last.psi_current_n)} current samples; at least {policy['min_drift_samples']} are needed in each comparison group.")
        else:
            st.caption(f"Data-change score (PSI): {last.psi:.3f}. Review threshold: {policy['drift_psi_threshold']}.")
