"""Read-only research views. All results come from saved, pinned artifacts."""
from datetime import datetime, timezone
import json
import os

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


def report_links(*items):
    st.markdown(" · ".join(artifacts.report_link(label, path) for label, path in items))


def unavailable():
    st.info("Results are not available in this deployment.")


def technical_details(doc, body=None, history_source=None):
    with st.expander("Technical details & reproducibility", expanded=False):
        st.caption("Exact identifiers are preserved below. These are source and reproducibility details, not measures of forecast accuracy.")
        values = dict(data_version=doc["data_version"], generator_version=doc["generator_version"],
                      mapping_version=core.MAPPING_VERSION, course_category_mapping=core.MAPPING,
                      mapping_source=core.SOURCE, release_revision=doc["release_revision"],
                      release_manifest_sha256=os.environ["TASK303_RELEASE_SHA256"],
                      model_recipe_sha256=doc["model_recipe_sha256"], recipe_sha256=doc["recipe_sha256"])
        if body is not None:
            values.update(model_version=body["model_version"], training_cutoff=body["training_cutoff"],
                          protocol=body["protocol"], as_of=body["as_of"], interval_status=body["interval_status"],
                          provenance=body["provenance"], calibration_evidence=body["calibration_evidence"])
        if history_source is not None:
            values["history_source"] = history_source
        st.json(values, expanded=False)
        st.download_button("Download reproducibility details", json.dumps(values, indent=2), "forecast-provenance.json", "application/json")
        report_links(("Model card", "reports/model-card.md"), ("Data governance", "docs/data-governance.md"))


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
    st.subheader("Explore the saved research")
    tabs = st.tabs(["Enrollment trends", "Weekly seasonality", "Decomposition", "Category comparison"])
    for tab, key, caption in zip(tabs, ["trend", "seasonality", "decomposition", "comparison"], [
        "Saved EDA: observed relative-day profiles and synthetic calendar trends are shown separately.",
        "Saved EDA: weekly patterns describe the simulation, not causal weekday effects in OULAD.",
        "Saved EDA: trend, seasonal and residual components of the synthetic series.",
        "Saved EDA: published-domain comparisons; categories are not individual courses."]):
        with tab:
            try:
                st.image(artifacts.read(root, key), caption=caption, width="stretch")
            except artifacts.ReportUnavailable:
                unavailable()
    report_links(("EDA report", "reports/eda.md"), ("Executed EDA notebook", "notebooks/02_eda.ipynb"))
    a, b = st.columns(2)
    with a, st.container(border=True):
        st.subheader("Cleaning & missing records")
        st.write("Recorded zero counts and unknown source days have different meanings. Undated registrations remain quarantined; missing records are not silently filled with zero. Flagged registration spikes are retained for review.")
        report_links(("Cleaning decisions & before/after evidence", "reports/cleaning.md"))
    with b, st.container(border=True):
        st.subheader("Features & chronological splits")
        st.write("Calendar inputs, lags of 1, 7, 14 and 28 days, and shifted rolling means use information available at the cutoff. Transforms use training history only; multistep forecasts never read future labels.")
        st.caption("Evaluation follows time order. The Model Performance page shows the saved final-test windows.")
        report_links(("Feature policy & split documentation", "reports/features.md"))
    st.subheader("Data dictionary")
    st.caption("Category-series schema used by this dashboard. The full project dictionary is linked below.")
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
    report_links(("Full data dictionary", "docs/data-dictionary.md"), ("Simulation assumptions", "config/simulation.yaml"))
    technical_details(doc)


def model_performance(root, doc, body, meta):
    protocol, domain = body["protocol"], body["grouping"]["code"]
    selected_model = meta.get("selected_model")
    with st.container(border=True):
        st.caption("SELECTED FORECAST MODEL")
        st.subheader(MODEL_NAMES.get(selected_model, "Saved forecasting model"))
        st.caption(f"{domain} · Input cutoff: {body['training_cutoff']} · {body['horizon_days']}-day forecast")
    try:
        comparison, origins = artifacts.metrics(root, protocol, domain)
        selected = comparison.loc[comparison.model == selected_model]
        if len(selected) != 1:
            raise artifacts.ReportUnavailable("Selected model evaluation unavailable.")
    except artifacts.ReportUnavailable:
        unavailable()
        report_links(("Model card", "reports/model-card.md"))
        technical_details(doc, body)
        return
    length = int(protocol[1:])
    start = (core.ANCHOR + pd.Timedelta(days=min(origins) + 1)).strftime("%d %b %Y")
    end = (core.ANCHOR + pd.Timedelta(days=max(origins) + length)).strftime("%d %b %Y")
    st.subheader("Saved final-test evaluation")
    st.caption(f"{domain} · {protocol} {'primary' if length == 28 else 'sensitivity'} protocol · {len(origins)} test origins · {start} – {end}")
    st.info(f"These results cover full {length}-day evaluation windows and the frozen model recipe. They are not live accuracy measurements for the selected cutoff or a shorter horizon.")
    row = selected.iloc[0]
    cols = st.columns(3)
    for col, label, value, help_text in [
        (cols[0], "MAE", f"{row.mae:,.2f}", "Mean absolute error · enrollments/day"),
        (cols[1], "RMSE", f"{row.rmse:,.2f}", "Root mean squared error · enrollments/day"),
        (cols[2], "MAPE", f"{row.mape:,.2f}%" if pd.notna(row.mape) and row.mape_status == "VALID" else "Not available", "Mean absolute percentage error · positive observations only")]:
        with col, st.container(border=True):
            st.metric(label, value)
            st.caption(help_text)
    st.caption(f"{int(row.n_pairs)} forecast/observation pairs; {int(row.n_positive)} positive and {int(row.n_zero)} zero observations. MAPE support: {row.coverage:.0%}. Large percentage errors can occur on low-count days.")
    with st.container(border=True):
        st.subheader("Compare evaluated models")
        comparison["Model"] = comparison.model.map(lambda model: MODEL_NAMES.get(model, model))
        chart = alt.Chart(comparison).mark_bar(color=charts.BLUE, cornerRadiusEnd=3).encode(
            x=alt.X("mae:Q", title="Mean absolute error (enrollments/day)"),
            y=alt.Y("Model:N", sort="x", title=None, axis=alt.Axis(labelLimit=250)),
            tooltip=["Model:N", alt.Tooltip("mae:Q", title="MAE", format=".4f"), alt.Tooltip("rmse:Q", title="RMSE", format=".4f")])
        st.altair_chart(charts.finish(chart, 180), width="stretch")
        st.dataframe(comparison[["Model", "mae", "rmse", "mape", "n_pairs"]].rename(columns={"mae": "MAE", "rmse": "RMSE", "mape": "MAPE (%)", "n_pairs": "Matched pairs"}), hide_index=True, width="stretch")
        st.caption("Lower error is better within the same evaluation setup. These few test origins do not establish robust superiority.")
    with st.expander("Chronological evaluation windows", expanded=False):
        rows = []
        for origin in origins:
            cutoff = core.ANCHOR + pd.Timedelta(days=origin)
            rows.append({"Training cutoff (UTC)": cutoff.date().isoformat(), "Evaluation from": (cutoff + pd.Timedelta(days=1)).date().isoformat(),
                         "Evaluation to": (cutoff + pd.Timedelta(days=length)).date().isoformat(), "Window (days)": length})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        st.caption("Expanding historical prefixes and time-ordered windows; no random shuffling. H56 is a sensitivity protocol, not a new tuning cohort.")
    st.subheader("What the intervals tell you")
    st.write("Residual-based exploratory bounds describe uncertainty without certifying 90% coverage. Some snapshots have no interval support. The small number of test origins does not support a reliable independent coverage interval.")
    report_links(("Model card & coverage evidence", "reports/model-card.md"), ("Exact final-test metrics", "reports/task208-run/final-metrics.csv"))
    technical_details(doc, body)


def monitoring(root, doc, client, url):
    with st.container(border=True):
        st.subheader("Forecast service")
        try:
            with st.spinner("Checking service readiness…"):
                health = core.api_json(client, "GET", "/health/ready")
                core.require(health.get("status") == "READY", "Invalid readiness response.")
            st.success("Service ready")
        except core.DashboardError:
            st.warning("The forecast service is temporarily unavailable. Please try again.")
        checked_at = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M:%S UTC")
        st.caption(f"Readiness checked: {checked_at}. This checks service availability, not forecast quality or data freshness.")
        a, b, c = st.columns([1, 1, 1])
        if a.button("Check again", width="stretch"):
            st.rerun()
        b.link_button("API documentation", f"{url}/docs", width="stretch")
        c.link_button("Health check", f"{url}/health/ready", width="stretch")
    st.subheader("Historical simulation")
    st.caption("Offline monitoring replay · Synthetic observations · No live student enrollment feed is connected")
    try:
        report = artifacts.document(root, "monitoring")
        inputs = report["inputs"]
        archive_sha = next(item["sha256"] for item in doc["files"] if item["path"] == "data/responses.zip")
        if inputs.get("data/responses.zip") != archive_sha or inputs.get("assignment/data/features/category-enrollment.parquet") != doc["data_version"] or report["label"] != "SIMULATED REPLAY":
            raise artifacts.ReportUnavailable("Monitoring source mismatch.")
    except artifacts.ReportUnavailable:
        st.info("Monitoring results are not available in this deployment.")
        report_links(("Monitoring report", "reports/monitoring.md"))
        return
    policy = report["policy"]
    domain = st.selectbox("Replay category", core.DOMAINS, key="monitoring_category")
    windows = pd.DataFrame([row for row in report["windows"] if row["series_id"] == domain])
    last = windows.iloc[-1]
    st.caption(f"H28 replay · Rolling {policy['rolling_days']}-day windows · Watermarks {windows.iloc[0].watermark[:10]} – {last.watermark[:10]} · Independent of the forecast filter")
    cols = st.columns(3)
    for col, label, value in [(cols[0], "Latest-window MAE", f"{last.mae:.2f}" if pd.notna(last.mae) else "Not available"),
                              (cols[1], "Latest-window MAPE", f"{last.mape_pct:.2f}%" if pd.notna(last.mape_pct) else "Not available"),
                              (cols[2], "Matched days in window", str(int(last.n_pairs)))]:
        with col, st.container(border=True):
            st.metric(label, value)
    tabs = st.tabs(["Rolling error", "Synthetic observations vs. forecast", "Alerts & drift"])
    with tabs[0]:
        data = windows.copy()
        data["date"] = pd.to_datetime(data.watermark, utc=True)
        a, b = st.columns(2)
        for col, field, label in [(a, "mae", "MAE (enrollments/day)"), (b, "mape_pct", "MAPE (%)")]:
            with col:
                st.subheader(label)
                chart = alt.Chart(data).mark_line(color=charts.BLUE).encode(
                    x=alt.X("date:T", title="Watermark (UTC)"), y=alt.Y(f"{field}:Q", title=label),
                    tooltip=[alt.Tooltip("date:T", title="Watermark"), alt.Tooltip(f"{field}:Q", title=label, format=".3f"), alt.Tooltip("n_pairs:Q", title="Matched days")])
                st.altair_chart(charts.finish(chart, 220), width="stretch")
        st.caption("MAE uses all arrived pairs; MAPE uses positive synthetic observations only. Empty early windows remain unavailable.")
    with tabs[1]:
        rows = []
        for pair in report["pairs"]:
            if pair["forecast"]["series_id"] == domain:
                for series, value in [("Saved forecast", pair["forecast"]["predicted"]), ("Synthetic observations", pair["actual"]["actual"])]:
                    rows.append(dict(date=pd.Timestamp(pair["forecast"]["target_date"]), series=series, enrollments=value))
        chart = alt.Chart(pd.DataFrame(rows)).mark_line(strokeWidth=2).encode(
            x=alt.X("date:T", title="Target date (UTC)"), y=alt.Y("enrollments:Q", title="Enrollments"),
            color=alt.Color("series:N", scale=alt.Scale(domain=["Synthetic observations", "Saved forecast"], range=[charts.SLATE, charts.BLUE])),
            strokeDash=alt.StrokeDash("series:N", legend=None),
            tooltip=[alt.Tooltip("date:T", title="Date"), alt.Tooltip("series:N", title="Series"), alt.Tooltip("enrollments:Q", title="Enrollments", format=".3f")])
        st.altair_chart(charts.finish(chart), width="stretch")
        st.caption("Saved historical backtest only. Arrival timestamps and delays were simulated; this is not a live enrollment stream.")
    with tabs[2]:
        alerts = [{"Watermark (UTC)": row["watermark"], "Metric": row["metric"].upper(), "Value": row["value"], "Threshold": row["threshold"], "Action": "Review and consider retraining"}
                  for row in report["alerts"] if row["series_id"] == domain]
        if alerts:
            st.dataframe(pd.DataFrame(alerts), hide_index=True, width="stretch")
        else:
            st.info("No saved alerts for this replay category.")
        if pd.isna(last.psi):
            st.info(f"Drift evidence unavailable: {int(last.psi_current_n)} current samples; the saved policy requires at least {policy['min_drift_samples']} in both windows.")
        else:
            st.write(f"Saved population stability index (PSI): {last.psi:.3f}")
    with st.expander("Saved alert policy & retraining criteria", expanded=False):
        st.write(f"MAE or MAPE alerts require at least {policy['min_error_pairs']} matched pairs and {policy['consecutive_windows']} distinct consecutive windows above {policy['relative_threshold']} × the same-category diagnostic reference. MAPE also requires at least {policy['min_mape_coverage']:.0%} positive-observation coverage.")
        st.write(f"PSI threshold: {policy['drift_psi_threshold']}; minimum {policy['min_drift_samples']} samples per comparison window. A near-zero reference uses absolute thresholds of {policy['absolute_mae_threshold']} enrollments/day for MAE or {policy['absolute_mape_threshold_pct']}% for MAPE.")
        st.caption("Alerts prompt investigation. This interface does not trigger training or change monitoring thresholds.")
    report_links(("Monitoring report", "reports/monitoring.md"), ("Executed notebook", "notebooks/07_monitoring.ipynb"), ("Exact replay results", "reports/monitoring-replay.json"))


def business_planning(root, body, history):
    from frontend.dashboard import date_label, summary_cards
    summary_cards(body)
    daily, weekly = core.plot_frames(history, body)
    st.caption(f"{body['grouping']['code']} · Cutoff {date_label(body['training_cutoff'])} · Synthetic forecast; scenario assumptions require business review")
    a, b = st.columns(2)
    with a, st.container(border=True):
        st.subheader("Demand timing")
        peak = max(body["predictions"], key=lambda row: row["point"])
        low = min(body["predictions"], key=lambda row: row["point"])
        st.write(f"The highest point forecast is **{peak['point']:,.1f} enrollments** on **{date_label(peak['date'])}**.")
        st.write(f"The lowest point forecast is **{low['point']:,.1f} enrollments** on **{date_label(low['date'])}**.")
        st.caption("Descriptive timing only. Tied values show the first date; these are point estimates, not guaranteed outcomes.")
    with b, st.container(border=True):
        st.subheader("Capacity & staffing")
        st.write("Compare enrollment flows with capacity for the same period and workload. Weekly onboarding capacity needs an explicit service rate and staffing roster; enrollments do not measure concurrent active students.")
        st.caption("This view does not calculate a staffing requirement or allocate a budget. A saved, illustrative onboarding scenario is available in the recommendations report.")
    with st.container(border=True):
        st.subheader("Expected enrollments by week")
        st.altair_chart(charts.weekly_chart(weekly), width="stretch")
        from frontend.dashboard import details_table
        st.dataframe(details_table(daily, weekly, True), hide_index=True, width="stretch")
        st.caption("Partial weeks retain only their covered-day forecasts. No capacity is prorated and marginal bounds are never summed.")
    with st.expander("Planning assumptions & limitations", expanded=False):
        st.write("Forecasts use a fixed synthetic enrollment scenario and precomputed model snapshots. Exploratory intervals do not guarantee coverage. Staffing, service rates, existing capacity, cost and marketing effectiveness need separate validation.")
        st.write("The saved report uses H28, cutoff 13 Aug 2026, and assumed dedicated onboarding teams. Its roster, costs and outcomes are not results for the currently selected forecast.")
    st.subheader("Marketing planning context")
    st.write("Use forecast timing to discuss campaign scheduling alongside confirmed available capacity. Campaign assumptions in the simulation do not establish causal uplift or a validated marketing budget.")
    report_links(("Business recommendations & saved scenario", "reports/business-recommendations.md"), ("Scenario inputs", "config/onboarding-scenario.yaml"), ("Delivery checklist", "reports/delivery-checklist.md"))
