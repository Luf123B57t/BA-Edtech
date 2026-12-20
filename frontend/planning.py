"""Present the pinned illustrative plan; never rerun business or model analysis."""
import pandas as pd
import streamlit as st

from frontend import artifacts


def show(root, doc):
    from frontend.dashboard import date_label
    st.info("Illustrative plan · Assumed weekly places · Simulated registrations")
    try:
        report = artifacts.document(root, "planning")
        if report["forecast_data_version"] != doc["data_version"]:
            raise artifacts.ReportUnavailable("Planning data version mismatch.")
    except artifacts.ReportUnavailable:
        st.info("The illustrative plan is not available in this deployment.")
        return
    scenario, weeks = report["scenario"], report["weeks"]
    st.subheader("Planning scenario")
    st.write(f"**{date_label(weeks[0]['start_date'])} – {date_label(weeks[-1]['end_date'])}** · Four weekly plans based on the forecast dated {date_label(report['forecast_as_of'])}.")
    st.caption("This example plans how many new course registrations can be accepted each week. Choose a category and week to update the plan below.")
    categories = ["All categories", *scenario["existing_instructors"]]
    week_options = ["All weeks", *(week["start_date"] for week in weeks)]
    labels = {week["start_date"]: f"Week {i + 1}: {date_label(week['start_date'])} – {date_label(week['end_date'])}" for i, week in enumerate(weeks)}
    prior = st.session_state.get("_edforecast_plan_selection", {})
    with st.container(border=True):
        a, b = st.columns(2)
        with a:
            category = st.selectbox("Category", categories, index=categories.index(prior.get("category", "All categories")), key="planning_category")
        with b:
            selected_week = st.selectbox("Week", week_options, index=week_options.index(prior.get("week", "All weeks")),
                                         format_func=lambda value: labels.get(value, value), key="planning_week")
    st.session_state["_edforecast_plan_selection"] = dict(category=category, week=selected_week)
    selected_weeks = [week for week in weeks if selected_week == "All weeks" or week["start_date"] == selected_week]
    selected_domains = list(scenario["existing_instructors"]) if category == "All categories" else [category]
    selected = [(week, domain, week["teams"][domain]) for week in selected_weeks for domain in selected_domains]
    outcomes = [row for row in report["retrospective_capacity"]["rows"]
                if row["domain"] in selected_domains and any(row["week_start"] == week["start_date"] for week in selected_weeks)]
    st.caption(f"Showing: {category} · {labels.get(selected_week, 'All four weeks')}. These filters are separate from Forecast Overview.")
    additions = [(week, domain, team) for week, domain, team in selected if team["capacity_after_staffing"] > team["existing_capacity"]]
    extra_places = sum(team["capacity_after_staffing"] - team["existing_capacity"] for _, _, team in selected)
    a, b = st.columns(2)
    a.metric("Weeks needing more places", f"{len({week['start_date'] for week, _, _ in additions})} / {len(selected_weeks)}")
    b.metric("Extra places planned", f"{extra_places:,}")
    st.caption("One place means capacity to accept one new registration during the week. Totals add places across the selected categories and weeks.")

    st.subheader("Weekly places plan")
    st.write("Compare expected registrations with available places, then review how many extra places the plan adds.")
    capacity, planned = [], []
    for week, domain, team in selected:
        base = {"Week from": week["start_date"], "Category": domain}
        capacity.append({**base, "Expected registrations": float(team["point"]), "Current places": team["existing_capacity"],
                         "Places still needed": float(team["existing_deficit"]), "Places not used": float(team["existing_slack"])})
        planned.append({**base, "Current places": team["existing_capacity"],
                        "Extra places": team["capacity_after_staffing"] - team["existing_capacity"], "Planned places": team["capacity_after_staffing"]})
    tabs = st.tabs(["Demand & available places", "Planned places"])
    with tabs[0]:
        st.dataframe(pd.DataFrame(capacity), hide_index=True, width="stretch", column_config={name: st.column_config.NumberColumn(format="%.2f") for name in ["Expected registrations", "Places still needed", "Places not used"]})
        st.caption("Places still needed = expected registrations above the current places. Zero means the current places are enough for the forecast. Forecast estimates may include decimals.")
    with tabs[1]:
        st.dataframe(pd.DataFrame(planned), hide_index=True, width="stretch")
        st.caption("Planned places = current places + extra places. Each week starts from the assumed current capacity; additions are not carried into later weeks.")
        st.caption(f"This example adds places in blocks of {scenario['signups_per_instructor_week']}. The planned addition may therefore be larger than the forecast's missing places.")

    st.subheader("Plan vs. simulated outcomes")
    st.caption("Compare planned places with the simulated counts recorded later. These are simulated outcomes, not real enrollment results.")
    failures = sum(row["shortfall"] > 0 for row in outcomes)
    shortfall = sum(row["shortfall"] for row in outcomes)
    a, b = st.columns(2)
    a.metric("Cases needing more places", f"{failures} / {len(outcomes)}")
    b.metric("Extra places needed in simulation", f"{shortfall:,}")
    st.caption("One case means one category in one week. Results follow the filters above.")
    outcome_table = [{"Week from": row["week_start"], "Category": row["domain"], "Simulated registrations": row["actual_simulated"],
                      "Planned places": row["capacity_after_staffing"], "Places still needed": row["shortfall"], "Places not used": row["spare_capacity"]} for row in outcomes]
    st.dataframe(pd.DataFrame(outcome_table), hide_index=True, width="stretch")
    if failures:
        st.warning(f"More places were needed in {failures} of {len(outcomes)} selected cases. Simulated registrations were higher than planned places.")
    else:
        st.info("Planned places were enough for the simulated registrations in this selection.")

    st.subheader("Actions to review")
    actions = [f"**{date_label(week['start_date'])} · {domain}:** confirm {team['capacity_after_staffing'] - team['existing_capacity']} extra places, bringing weekly capacity to {team['capacity_after_staffing']}." for week, domain, team in additions]
    if not actions:
        actions.append("No extra places are proposed for this selection; confirm the current places are available.")
    actions.append("Confirm that the planned places can actually be made available.")
    if failures:
        actions.append(f"Review the {failures} cases that needed more places before using a similar plan.")
    st.markdown("\n".join(f"- {action}" for action in actions))
    with st.expander("Planning assumptions", expanded=False):
        st.markdown(
            f"- **Current weekly places:** STEM {weeks[0]['teams']['STEM']['existing_capacity']}; Social Sciences {weeks[0]['teams']['Social Sciences']['existing_capacity']}.\n"
            "- Places belong to their own categories and are not shared.\n"
            f"- Extra places are added in blocks of {scenario['signups_per_instructor_week']} in this example.\n"
            "- Actual registrations may be higher or lower than the forecast.\n"
            "- Available places are assumed and need confirmation."
        )
