"""Staffing, capacity and marketing views over immutable saved forecasts."""
from dataclasses import asdict
from decimal import Decimal

import altair as alt
import pandas as pd
import streamlit as st

from frontend import artifacts, charts
from frontend import planning_model as model

COLORS = ["#2563eb", "#b5632b"]
MODE_LABELS = {"Saved default scenario": "Use default settings", "Custom what-if scenario": "Adjust staffing & budget"}
FIELDS = {
    "week_start": "Week from", "week_end": "Week through", "category": "Category",
    "expected_registrations": "Expected registrations", "baseline_staff": "Baseline staff",
    "required_staff": "Required staff", "additional_staff": "Additional staff-weeks",
    "current_capacity": "Baseline capacity", "additional_capacity": "Additional capacity",
    "planned_capacity": "Planned capacity", "forecast_shortage": "Forecast shortage",
    "baseline_spare_capacity": "Baseline spare capacity",
    "additional_staffing_cost_vnd": "Additional staffing cost (VND)",
    "marketing_allocated_vnd": "Marketing allocation (VND)", "marketing_share_pct": "Share of weekly budget (%)",
    "weekly_shared_budget_vnd": "Shared weekly budget (VND)", "weekly_retained_vnd": "Shared retained balance (VND)",
    "simulated_registrations": "Simulated registrations", "remaining_shortage": "Remaining shortage",
    "unused_capacity": "Unused capacity",
}


def frame(rows):
    return pd.DataFrame([{k: float(v) if isinstance(v, Decimal) else v for k, v in r.items()} for r in rows])


def table(rows, fields):
    df = frame(rows)[fields].rename(columns=FIELDS)
    config = {FIELDS[k]: st.column_config.NumberColumn(format="%.2f") for k in fields
              if k in ["expected_registrations", "forecast_shortage", "baseline_spare_capacity", "marketing_share_pct"]}
    st.dataframe(df, hide_index=True, width="stretch", column_config=config)


def capacity_chart(rows, outcome=False):
    fields = ["planned_capacity", "simulated_registrations"] if outcome else ["expected_registrations", "current_capacity", "planned_capacity"]
    df = frame(rows).melt(id_vars=["week_start", "category"], value_vars=fields, var_name="series", value_name="registrations")
    df["series"] = df.series.map(FIELDS)
    chart = alt.Chart(df).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("week_start:N", title="Week from (2026)", axis=alt.Axis(labelAngle=0, labelExpr="slice(datum.label, 5)")),
        xOffset=alt.XOffset("series:N", sort=[FIELDS[k] for k in fields]),
        y=alt.Y("registrations:Q", title="Registrations / week"),
        color=alt.Color("series:N", scale=alt.Scale(domain=[FIELDS[k] for k in fields], range=["#2563eb", "#94a3b8", "#14243d"][:len(fields)])),
        tooltip=["week_start:N", "category:N", "series:N", alt.Tooltip("registrations:Q", format=",.2f")])
    return charts.finish(chart)


def marketing_chart(rows):
    chart = alt.Chart(frame(rows)).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("week_start:N", title="Week from (2026)", axis=alt.Axis(labelAngle=0, labelExpr="slice(datum.label, 5)")),
        y=alt.Y("marketing_allocated_vnd:Q", title="Marketing allocation (VND / week)", axis=alt.Axis(format="~s")),
        color=alt.Color("category:N", scale=alt.Scale(domain=list(model.DOMAINS), range=COLORS)),
        tooltip=["week_start:N", "category:N", alt.Tooltip("marketing_allocated_vnd:Q", format=","),
                 alt.Tooltip("marketing_share_pct:Q", format=".2f")])
    return charts.finish(chart)


def reset():
    st.session_state["planning_mode"] = "Saved default scenario"
    st.session_state["_planning_mode"] = "Saved default scenario"
    st.session_state["_planning_assumptions"] = asdict(model.DEFAULT)
    for name in asdict(model.DEFAULT):
        st.session_state.pop(f"plan_{name}", None)


def controls():
    st.session_state.setdefault("_planning_assumptions", asdict(model.DEFAULT))
    a, b = st.columns([3, 1])
    with a:
        modes = ["Saved default scenario", "Custom what-if scenario"]
        mode = st.radio("Plan settings", modes, format_func=MODE_LABELS.get, index=modes.index(st.session_state.get("_planning_mode", modes[0])), horizontal=True, key="planning_mode")
        st.session_state["_planning_mode"] = mode
    with b:
        st.button("Reset to default", key="planning_reset", on_click=reset, width="stretch")
    if mode == "Saved default scenario":
        return model.DEFAULT, mode
    st.info("Adjust the staff numbers, weekly workload and budgets below to see how your plan changes.")
    with st.expander("Your planning settings", expanded=True):
        labels = ["Current STEM staff", "Current Social Sciences staff", "Registrations handled per staff each week", "Cost per extra staff member per week (VND)", "Weekly marketing budget (VND)"]
        values = {}
        cols = st.columns(3)
        for i, (name, prior) in enumerate(st.session_state["_planning_assumptions"].items()):
            with cols[i % 3]:
                values[name] = st.number_input(labels[i], min_value=1 if name == "productivity" else 0,
                    max_value=1_000_000 if i < 3 else 1_000_000_000_000, value=prior,
                    step=1 if i < 3 else 100_000, key=f"plan_{name}")
        st.session_state["_planning_assumptions"] = values
    return model.Assumptions(**values), mode


def export_rows(rows, outcomes, assumptions, mode, metadata):
    actuals = {(r["week_start"], r["category"]): r for r in outcomes}
    return [{**r, **{f"saved_default_{k}": v for k, v in actuals[r["week_start"], r["category"]].items() if k not in ("week_start", "category")},
             **{f"assumption_{k}": v for k, v in asdict(assumptions).items()}, "scenario_mode": mode,
             "planning_version": model.VERSION, "forecast_cutoff": model.AS_OF,
             "forecast_source": model.SOURCE.format(category=r["category"]), "data_version": metadata["forecast_data_version"],
             "model_version": metadata["forecast_model_versions"][r["category"]]} for r in rows]


def show(root, doc):
    from frontend.dashboard import date_label
    st.info("Illustrative planning scenario. Forecasts use synthetic enrollment data, and business costs are assumed.")
    try:
        weekly, _, actuals, metadata = model.load_inputs(root, doc["data_version"])
    except (artifacts.ReportUnavailable, ValueError, OSError, KeyError):
        st.info("The illustrative plan is not available in this deployment.")
        return
    st.write("**Forecast cutoff: 13 Aug 2026 · Forecast period: 14 Aug–10 Sep 2026 · H28**")
    st.caption("Four complete seven-day weeks. This fixed saved scenario is independent of the Data through selector on Forecast Overview.")
    prior = st.session_state.get("_edforecast_plan_selection", {})
    weeks = list(dict.fromkeys(r["week_start"] for r in weekly))
    categories, week_options = ["All categories", *model.DOMAINS], ["All weeks", *weeks]
    with st.container(border=True):
        a, b = st.columns(2)
        with a:
            category = st.selectbox("Category", categories, index=categories.index(prior.get("category", "All categories")), key="planning_category")
        with b:
            week = st.selectbox("Week", week_options, index=week_options.index(prior.get("week", "All weeks")),
                format_func=lambda x: "All weeks" if x == "All weeks" else f"Week {weeks.index(x)+1}: {date_label(x)}", key="planning_week")
    st.session_state["_edforecast_plan_selection"] = dict(category=category, week=week)
    assumptions, mode = controls()
    all_rows = model.calculate(weekly, assumptions)
    rows = model.select(all_rows, category, week)
    selected_all_categories = model.select(all_rows, week=week)
    totals = model.summary(rows)
    shared = model.summary(selected_all_categories)
    reserved_scope = category == "All categories"
    marketing = totals["marketing_reserved_vnd"] if reserved_scope else totals["marketing_allocated_vnd"]
    combined = totals["additional_staffing_cost_vnd"] + marketing
    st.caption(f"Showing: {category} · {date_label(week) if week != 'All weeks' else 'All four weeks'} · {'Default settings' if mode == 'Saved default scenario' else 'Your settings'}.")
    for values in [
        [("Expected registrations", f"{totals['expected_registrations']:,.2f}"), ("Additional staff-weeks", f"{totals['additional_staff']:,}"), ("Additional capacity", f"{totals['additional_capacity']:,}")],
        [("Additional staffing cost", f"{totals['additional_staffing_cost_vnd']/1e6:,.2f}M VND"), ("Marketing budget", f"{marketing/1e6:,.2f}M VND"), ("Combined planning budget", f"{combined/1e6:,.2f}M VND")]]:
        for col, (label, value) in zip(st.columns(3), values):
            with col, st.container(border=True):
                st.metric(label, value)
    st.caption("Capacity totals add registration places across selected weeks. Staff-weeks are temporary weekly additions; existing baseline payroll is excluded. M VND = million Vietnamese dong.")
    st.caption("Marketing and combined cards include the shared reserved budget once per selected week." if reserved_scope else
               "Marketing and combined cards include this category's allocated share. Shared weekly allocations are calculated across both categories before filtering and are never renormalized.")
    frozen_rows = model.calculate(weekly)
    outcomes = model.select(model.compare_outcomes(frozen_rows, actuals), category, week)
    exported = export_rows(rows, outcomes, assumptions, mode, metadata)
    st.download_button("Download displayed plan CSV", model.csv_bytes(exported), file_name=f"business-plan-{model.VERSION}-{'saved' if mode == 'Saved default scenario' else 'custom'}-{category.lower().replace(' ', '-')}.csv", mime="text/csv", key="planning_csv")
    staffing, marketing_tab, retrospective = st.tabs(["Staffing & Capacity", "Marketing Budget", "Plan vs. Outcomes"])
    with staffing:
        for c in dict.fromkeys(r["category"] for r in rows):
            st.subheader(c)
            st.altair_chart(capacity_chart([r for r in rows if r["category"] == c]), width="stretch")
        table(rows, ["week_start", "category", "expected_registrations", "current_capacity", "forecast_shortage", "baseline_spare_capacity", "additional_capacity", "planned_capacity"])
        st.subheader("Weekly staffing requirements")
        table(rows, ["week_start", "category", "required_staff", "baseline_staff", "additional_staff", "additional_staffing_cost_vnd"])
        st.subheader("Operational actions")
        actions = [f"**{date_label(r['week_start'])} · {r['category']}:** confirm {r['additional_staff']} temporary staff for this week, adding {r['additional_capacity']} registration places at an additional cost of {r['additional_staffing_cost_vnd']:,} VND." for r in rows if r["additional_staff"]]
        st.markdown("\n".join(f"- {a}" for a in actions) if actions else "No additional staff are proposed for this selection; confirm baseline staff availability.")
        st.caption("Required staff = ceiling(expected registrations ÷ productivity). Capacity is category-specific. Each week restarts from baseline; additions do not carry forward.")
    with marketing_tab:
        st.altair_chart(marketing_chart(rows), width="stretch")
        category_totals = [{"Category": c, "Allocated budget (VND)": sum(r["marketing_allocated_vnd"] for r in rows if r["category"] == c)} for c in dict.fromkeys(r["category"] for r in rows)]
        st.dataframe(pd.DataFrame(category_totals), hide_index=True, width="stretch")
        table(rows, ["week_start", "category", "baseline_spare_capacity", "marketing_allocated_vnd", "marketing_share_pct"])
        balances = [next(r for r in selected_all_categories if r["week_start"] == w) for w in dict.fromkeys(r["week_start"] for r in rows)]
        table(balances, ["week_start", "weekly_shared_budget_vnd", "weekly_retained_vnd"])
        st.write(f"**Shared budget across selected weeks:** {shared['marketing_reserved_vnd']:,} VND reserved · {shared['marketing_allocated_vnd']:,} VND allocated · {shared['marketing_retained_vnd']:,} VND retained.")
        st.caption("Illustrative capacity-based allocation heuristic: allocate each category floor(shared weekly budget × its baseline spare capacity ÷ total baseline spare capacity). Expansion capacity is excluded. If both categories have zero spare capacity, retain the whole budget. Integer rounding balances are retained.")
        st.caption("This rule does not estimate marketing ROI, conversion, revenue, profit, acquisition cost or causal campaign effects.")
    with retrospective:
        st.caption("Frozen saved default plan compared with subsequent synthetic registrations. This comparison keeps the original 17/8 staff and 40 registrations per staff-week, even when you adjust the planning settings.")
        failures = sum(r["remaining_shortage"] > 0 for r in outcomes)
        shortage = sum(r["remaining_shortage"] for r in outcomes)
        a, b = st.columns(2)
        a.metric("Cases with remaining shortage", f"{failures} / {len(outcomes)}")
        b.metric("Registrations above planned capacity", f"{shortage:,}")
        for c in dict.fromkeys(r["category"] for r in outcomes):
            st.subheader(c)
            st.altair_chart(capacity_chart([r for r in outcomes if r["category"] == c], outcome=True), width="stretch")
        table(outcomes, ["week_start", "category", "planned_capacity", "simulated_registrations", "remaining_shortage", "unused_capacity"])
        st.warning("A point forecast does not guarantee sufficient capacity. Review weeks with remaining shortages before operational use.")
        st.caption("One case is one category-week. These are synthetic outcomes, not observed unmet real demand or observed counterfactual marketing outcomes. Outcomes are never used to calculate recommendations.")
    with st.expander("Planning assumptions & data sources", expanded=False):
        st.caption("These are the settings used for the plan shown above." )
        staffing_info, cost_info = st.columns(2)
        with staffing_info:
            st.subheader("Staffing & workload")
            st.markdown(
                f"**STEM:** {assumptions.stem_staff:,} current staff per week  \n"
                f"**Social Sciences:** {assumptions.social_staff:,} current staff per week  \n"
                f"**Weekly workload:** {assumptions.productivity:,} registrations per staff member"
            )
        with cost_info:
            st.subheader("Costs & marketing")
            st.markdown(
                f"**Extra staff:** {assumptions.staff_cost_vnd:,} VND per person per week  \n"
                f"**Marketing:** {assumptions.weekly_budget_vnd:,} VND per week, shared across both categories"
            )
            st.caption("Staffing costs cover extra staff only; existing payroll is excluded.")
        st.divider()
        st.subheader("Where the forecast comes from")
        st.markdown(
            f"**Data through:** {date_label(metadata['forecast_as_of'])}  \n"
            f"**Forecast period:** {date_label(metadata['forecast_start'])} – {date_label(metadata['forecast_end'])} ({metadata['horizon_days']} days)  \n"
            "**Model:** Histogram Gradient Boosting  \n"
            "**Data:** OULAD-informed synthetic registrations, grouped into STEM and Social Sciences."
        )
        st.caption("Adjusting these settings recalculates the plan using the same saved forecast. The forecast does not change.")
        st.markdown(
            "[View saved forecast source](https://github.com/Luf123B57t/BA-Edtech/blob/4d67525303892dbf4f735ebd15b3061ede1c7d31/data/responses.zip) · "
            "[View original planning results](https://github.com/Luf123B57t/BA-Edtech/blob/4d67525303892dbf4f735ebd15b3061ede1c7d31/assignment/reports/onboarding-recommendations.json)"
        )
        st.subheader("How the plan works")
        st.markdown(
            "- Each week starts with the current staff numbers; extra staff are added for that week only.\n"
            "- Staff and capacity stay within their own category.\n"
            "- Marketing goes to categories with spare capacity before extra staff are added; any unallocated money is retained.\n"
            "- Plan vs. Outcomes always reviews the original default plan against later simulated registrations."
        )
        st.caption("Staffing, workload, costs and budgets are illustrative assumptions, not observed OULAD values. Synthetic forecasts cannot guarantee sufficient capacity or marketing returns.")
        st.caption("The plan CSV includes source references and forecast, data and model versions.")
