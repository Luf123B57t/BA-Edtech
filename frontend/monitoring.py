"""EdForecast Monitoring: pinned synthetic offline replay, with arrival-aware PSI."""
from datetime import datetime, timezone

import altair as alt
import pandas as pd
import streamlit as st

from app import dashboard as core
from frontend import artifacts, charts


def load_report(root, doc):
    report = artifacts.document(root, "monitoring")
    archive_sha = next(item["sha256"] for item in doc["files"] if item["path"] == "data/responses.zip")
    if (report["inputs"].get("data/responses.zip") != archive_sha
            or report["inputs"].get("assignment/data/features/category-enrollment.parquet") != doc["data_version"]
            or report.get("display_label") != "SYNTHETIC OFFLINE REPLAY"):
        raise artifacts.ReportUnavailable("Monitoring source mismatch.")
    return report


def psi_chart(windows, threshold):
    data = windows.copy()
    data["date"] = pd.to_datetime(data.watermark, utc=True)
    line = alt.Chart(data).mark_line(color=charts.BLUE, point=True).encode(
        x=alt.X("date:T", title="Replay watermark (UTC)", scale=alt.Scale(type="utc")),
        y=alt.Y("psi:Q", title="Population stability index (PSI)", scale=alt.Scale(zero=True)),
        tooltip=[alt.Tooltip("watermark:N", title="Watermark"), alt.Tooltip("psi:Q", format=".6f"),
                 alt.Tooltip("psi_reference_n:Q", title="Reference samples"),
                 alt.Tooltip("psi_current_n:Q", title="Current samples"), "data_drift_status:N"])
    rule = alt.Chart(pd.DataFrame({"threshold": [threshold]})).mark_rule(color="#d97706", strokeDash=[6, 4]).encode(y="threshold:Q")
    missing = data.loc[data.psi.isna()].copy()
    # A shaded time band has no numeric PSI reading; nulls never become zero.
    layers = []
    if not missing.empty:
        first_available = data.loc[data.psi.notna(), "date"]
        end = first_available.iloc[0] if not first_available.empty else data.date.max() + pd.Timedelta(days=1)
        shade = alt.Chart(pd.DataFrame({"start": [data.date.min()], "end": [end]})).mark_rect(color="#e2e8f0", opacity=.45).encode(
            x=alt.X("start:T", scale=alt.Scale(type="utc")), x2="end:T")
        layers.append(shade)
    return charts.finish(alt.layer(*layers, line, rule), 270)


def distribution_chart(report, domain, watermark):
    """Use saved arrival timestamps to build the selected comparison, without fitting."""
    reference = [r for r in report["distribution"] if r["series_id"] == domain]
    end = pd.Timestamp(watermark["window_end"]) if watermark["window_end"] else None
    values = [p["actual"]["actual"] for p in report["pairs"]
              if p["forecast"]["series_id"] == domain
              and pd.Timestamp(p["actual"]["arrived_at"]) <= pd.Timestamp(watermark["watermark"])
              and end is not None and end - pd.Timedelta(days=112) < pd.Timestamp(p["actual"]["target_date"]) <= end]
    from bisect import bisect_right
    counts = [0] * len(reference)
    for value in values:
        counts[bisect_right(report["policy"]["drift_bin_edges"], value)] += 1
    rows = []
    for r, count in zip(reference, counts):
        rows.append({"bin": r["bin"], "distribution": "Reference", "proportion": r["reference_proportion"],
                     "count": r["reference_count"], "samples": r["reference_n"]})
        if values:
            rows.append({"bin": r["bin"], "distribution": "Current", "proportion": (count + .5) / (len(values) + .5 * len(reference)),
                         "count": count, "samples": len(values)})
    chart = alt.Chart(pd.DataFrame(rows)).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("bin:N", sort=[r["bin"] for r in reference], title="Daily enrollments", axis=alt.Axis(labelAngle=0)),
        xOffset="distribution:N", y=alt.Y("proportion:Q", title="Smoothed proportion", axis=alt.Axis(format=".0%")),
        color=alt.Color("distribution:N", scale=alt.Scale(domain=["Reference", "Current"], range=[charts.SLATE, charts.BLUE])),
        tooltip=["distribution:N", "bin:N", alt.Tooltip("count:Q", title="Raw count"),
                 alt.Tooltip("samples:Q", title="Samples"), alt.Tooltip("proportion:Q", format=".6f")])
    return charts.finish(chart, 270)


def render(root, doc, client, url):
    from frontend.dashboard import date_label
    with st.container(border=True):
        st.subheader("Service availability")
        try:
            with st.spinner("Checking service readiness…"):
                health = core.api_json(client, "GET", "/health/ready")
                core.require(health.get("status") == "READY", "Invalid readiness response.")
            st.success("Ready · The forecast service is responding.")
        except core.DashboardError:
            st.warning("The forecast service is temporarily unavailable. Please try again.")
        st.caption(f"Checked {datetime.now(timezone.utc):%d %b %Y, %H:%M:%S UTC} · Service availability is separate from forecast quality.")
        if st.button("Check again", key="check_service"):
            st.rerun()
    st.subheader("Monitoring overview")
    st.caption("Synthetic offline replay · Saved forecasts and simulated enrollment arrivals. No live production monitoring.")
    try:
        report = load_report(root, doc)
    except (artifacts.ReportUnavailable, KeyError, TypeError, ValueError):
        st.info("Monitoring results are not available in this deployment.")
        return
    policy, coverage = report["policy"], report["coverage"]
    st.write(f"**Monitoring period:** {date_label(coverage['target_start'])} – {date_label(coverage['target_end'])}")
    st.caption(f"112 days per category · {len(report['pairs'])} forecast–actual pairs · Final review: {date_label(coverage['replay_final_watermark'])}")
    all_windows = pd.DataFrame(report["windows"])
    dates = all_windows.watermark.drop_duplicates().tolist()
    a, b = st.columns(2)
    with a:
        domain = st.selectbox("Category", core.DOMAINS, key="monitoring_category")
    with b:
        selected = st.selectbox("Review date (UTC)", dates, index=len(dates) - 1,
                                format_func=date_label, key="monitoring_watermark")
    windows = all_windows.loc[all_windows.series_id.eq(domain)].copy()
    last = windows.loc[windows.watermark.eq(selected)].iloc[0]
    visible_windows = windows.loc[pd.to_datetime(windows.watermark, utc=True).le(pd.Timestamp(selected))]
    state = ("Insufficient data" if pd.isna(last.psi) else "Drift detected"
             if last.psi > policy["drift_psi_threshold"] else "No drift detected")
    readings = [("Rolling MAE", f"{last.mae:.2f}" if pd.notna(last.mae) else "Not available", "Average daily error · enrollments/day"),
                ("Rolling MAPE", f"{last.mape_pct:.2f}%" if pd.notna(last.mape_pct) else "Not available", "Average percentage error · positive-count days"),
                ("Data drift (PSI)", f"{last.psi:.6f}" if pd.notna(last.psi) else "Not available", "Changes in the enrollment distribution")]
    for col, (label, value, explanation) in zip(st.columns(3), readings):
        with col, st.container(border=True):
            st.metric(label, value)
            st.caption(explanation)
            if label == "Data drift (PSI)":
                st.markdown(f"**{state}**")
    tabs = st.tabs(["Forecast Performance", "Data Drift", "Alerts & Actions"])
    with tabs[0]:
        st.subheader("Forecast errors over time")
        st.caption("Lower errors indicate a closer match to simulated enrollments. Each review uses up to 28 recent target days.")
        data = visible_windows.copy()
        data["date"] = pd.to_datetime(data.watermark, utc=True)
        a, b = st.columns(2)
        for col, field, name, metric in [(a, "mae", "MAE (enrollments/day)", "mae"), (b, "mape_pct", "MAPE (%)", "mape")]:
            with col:
                line = alt.Chart(data).mark_line(color=charts.BLUE).encode(
                    x=alt.X("date:T", title="Review date (UTC)", scale=alt.Scale(type="utc")), y=alt.Y(f"{field}:Q", title=name),
                    tooltip=["watermark:N", alt.Tooltip(f"{field}:Q", format=".3f"), alt.Tooltip("n_pairs:Q", title="Compared days")])
                rule = alt.Chart(pd.DataFrame({"limit": [last.breaches[metric]["limit"]]})).mark_rule(color="#d97706", strokeDash=[6, 4]).encode(y="limit:Q")
                st.altair_chart(charts.finish(line + rule, 230), width="stretch")
        with st.expander("Forecast vs. simulated enrollments", expanded=False):
            rows = []
            for pair in report["pairs"]:
                if pair["forecast"]["series_id"] == domain and pd.Timestamp(pair["actual"]["arrived_at"]) <= pd.Timestamp(selected):
                    for series, value in [("Forecast", pair["forecast"]["predicted"]), ("Simulated counts", pair["actual"]["actual"])]:
                        rows.append({"date": pd.Timestamp(pair["forecast"]["target_date"]), "series": series, "enrollments": value})
            if rows:
                chart = alt.Chart(pd.DataFrame(rows)).mark_line(strokeWidth=2).encode(
                    x=alt.X("date:T", title="Target date (UTC)"), y=alt.Y("enrollments:Q", title="Enrollments"),
                    color=alt.Color("series:N", scale=alt.Scale(domain=["Simulated counts", "Forecast"], range=[charts.SLATE, charts.BLUE])),
                    tooltip=["date:T", "series:N", alt.Tooltip("enrollments:Q", format=".3f")])
                st.altair_chart(charts.finish(chart), width="stretch")
            else:
                st.info("No observations have arrived at this review date.")
        with st.expander("Performance calculation details", expanded=False):
            st.write(f"Error window: {date_label(last.window_start) if last.window_start else 'Not available'} – {date_label(last.window_end) if last.window_end else 'Not available'}")
            st.write(f"Matched days: {int(last.n_pairs)} · Positive counts: {int(last.n_positive)} · Zero counts: {int(last.n_zero)}")
            st.write(f"MAPE coverage: {last.mape_coverage:.1%}" if pd.notna(last.mape_coverage) else "MAPE coverage: not available")
            st.caption("Only observations delivered by the review watermark are used. Initial partial-window errors are descriptive. Dashed chart lines are the category's unchanged validation alert thresholds.")
    with tabs[1]:
        st.subheader("Enrollment distribution changes")
        st.write(f"**{state}.** " + ("More enrollment observations are needed before PSI can be assessed." if pd.isna(last.psi)
                 else "Review input quality, arrival completeness and seasonal changes before deciding on a model update." if state == "Drift detected"
                 else "Continue collecting observations and reviewing forecast errors."))
        st.altair_chart(psi_chart(visible_windows, policy["drift_psi_threshold"]), width="stretch")
        st.caption("Gray shading marks insufficient data; unavailable PSI remains a gap. The dashed line is the review threshold.")
        st.altair_chart(distribution_chart(report, domain, last.to_dict()), width="stretch")
        st.caption("Reference and current enrollment distributions at the selected review date.")
        with st.expander("Data drift calculation details", expanded=False):
            st.write("PSI compares the proportions of enrollment counts in fixed bins. A larger value indicates a greater distribution change.")
            st.latex(r"\mathrm{PSI}=\sum_b(q_b-p_b)\ln(q_b/p_b)")
            st.write(f"Reference: {date_label(coverage['reference_start'])} – {date_label(coverage['reference_end'])}. Current window: up to {policy['drift_days']} target days.")
            st.write(f"Reference samples: {int(last.psi_reference_n)} · Current samples: {int(last.psi_current_n)} · Minimum: {policy['min_drift_samples']} in each distribution.")
            st.caption("Fixed bin edges: 1, 20, 40, 80, 160; [lower, upper) boundaries. Add 0.5 to each bin count before normalization. PSI alerts require a value strictly greater than 0.2.")
            comparisons = []
            for row in all_windows.loc[all_windows.watermark.eq(selected)].to_dict("records"):
                comparisons.append({"Category": row["series_id"], "PSI": f"{row['psi']:.6f}" if pd.notna(row["psi"]) else "Not available",
                                    "Status": "Insufficient data" if pd.isna(row["psi"]) else "Drift detected" if row["psi"] > policy["drift_psi_threshold"] else "No drift detected",
                                    "Reference samples": row["psi_reference_n"], "Current samples": row["psi_current_n"]})
            st.dataframe(pd.DataFrame(comparisons), hide_index=True, width="stretch")
    with tabs[2]:
        alerts = [a for a in report["alerts"] if a["series_id"] == domain and pd.Timestamp(a["watermark"]) <= pd.Timestamp(selected)]
        performance = sum(a["alert_type"] == "FORECAST_PERFORMANCE" for a in alerts)
        drift = sum(a["alert_type"] == "DATA_DRIFT" for a in alerts)
        st.subheader("Recorded alerts")
        st.caption(f"{domain} through {date_label(selected)} · {performance} performance alerts · {drift} data drift alerts")
        if alerts:
            st.dataframe(pd.DataFrame([{
                "Detected (UTC)": date_label(a["watermark"]), "Type": "Data drift" if a["metric"] == "psi" else "Forecast performance",
                "Metric": a["metric"].upper(), "Recorded value": f"{a['value']:.6f}" if a["metric"] == "psi" else f"{a['value']:.2f}" + ("%" if a["metric"] == "mape" else ""),
                "Recommended action": "Check data quality, late arrivals and seasonal enrollment changes." if a["metric"] == "psi" else "Check forecast errors and matched counts; review whether the model needs updating.",
            } for a in alerts]), hide_index=True, width="stretch")
        else:
            st.info("No recorded alerts through this review date.")
        st.write("**Next action:** review the affected dates and input data. Data drift and forecast errors need separate checks. Retraining requires a review decision; PSI alone does not trigger retraining.")
        with st.expander("Alert policy and full replay totals", expanded=False):
            total_performance = sum(a["metric"] != "psi" for a in report["alerts"])
            total_drift = len(report["alerts"]) - total_performance
            st.write(f"Full replay, both categories: {total_performance} performance alerts and {total_drift} data drift alerts.")
            reference = report["reference"][domain]
            st.write(f"Validation reference: MAE {reference['mae']:.6f} enrollments/day; MAPE {reference['mape_pct']:.6f}%; {reference['n_pairs']} diagnostic pairs.")
            st.markdown(f"- Error alerts need at least **{policy['min_error_pairs']} pairs**, above **{policy['relative_threshold']} × validation reference**, for **{policy['consecutive_windows']} consecutive distinct window ends**.\n"
                        f"- MAPE uses positive counts and requires **{policy['min_mape_coverage']:.0%} coverage**. Near-zero reference limits: MAE **{policy['absolute_mae_threshold']}** or MAPE **{policy['absolute_mape_threshold_pct']}%**.\n"
                        "- One eligible PSI value **> 0.2** records a data-drift alert. Repeated unchanged windows do not create new alerts.")
        with st.expander("Replay assumptions and source versions", expanded=False):
            st.caption("Counts arrive next day at 09:00 UTC; every ninth target is delayed three extra days. Review watermarks are 23:59 UTC. The last target is 3 December; its observation arrives on 4 December.")
            st.caption("The first two H28 forecasts are unchanged published snapshots. The last two are saved monitoring-only forecasts, outside the original final-test evaluation and API. Viewing this page never fits a model.")
            st.caption("Forecast fits assume source history is available through origin end-of-day. Monitoring delivery is a separate simulated channel; training under that same delayed stream has not been validated.")
            st.write(f"Policy: {policy['policy_version']} · Extension: {report['extension_version']}")
            st.write(f"Source data SHA-256: {doc['data_version']}")
            st.caption("Model versions: " + "; ".join(last.model_versions))
