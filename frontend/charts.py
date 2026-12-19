"""Charts display validated response values; never estimate or fit data."""
import altair as alt
import pandas as pd

BLUE = "#2563eb"
SLATE = "#64748b"


def finish(chart, height=260):
    return (chart.properties(height=height).configure_view(stroke=None)
            .configure_axis(gridColor="#eef2f6", labelColor="#64748b", titleColor="#475569",
                            labelFontSize=11, titleFontSize=12, titleFontWeight=400, domain=False, tickSize=0)
            .configure_legend(orient="bottom", title=None, labelColor="#475569", symbolStrokeWidth=3))


def daily_chart(history, daily, cutoff):
    historical = history[["date", "category_enrollments"]].rename(columns={"category_enrollments": "enrollments"}).copy()
    historical["series"] = "Historical simulation"
    future = daily[["date", "point"]].rename(columns={"point": "enrollments"}).copy()
    future["series"] = "Expected enrollments"
    x = alt.X("date:T", title="Date (UTC)", axis=alt.Axis(format="%d %b", tickCount=6, labelOverlap="greedy"),
              scale=alt.Scale(domain=[history.date.min(), daily.date.max() + pd.Timedelta(days=1)]))
    y = alt.Y("enrollments:Q", title="Enrollments", scale=alt.Scale(zero=True))
    lines = alt.Chart(pd.concat([historical, future], ignore_index=True)).mark_line(strokeWidth=2.4).encode(
        x=x, y=y,
        color=alt.Color("series:N", scale=alt.Scale(domain=["Historical simulation", "Expected enrollments"], range=[SLATE, BLUE])),
        strokeDash=alt.StrokeDash("series:N", scale=alt.Scale(domain=["Historical simulation", "Expected enrollments"], range=[[1, 0], [6, 3]]), legend=None),
        tooltip=[alt.Tooltip("date:T", title="Date", format="%d %b %Y"), alt.Tooltip("series:N", title="Series"), alt.Tooltip("enrollments:Q", title="Enrollments", format=".6f")])
    valid = daily.loc[daily.lower.notna() & daily.upper.notna()].copy()
    tooltips = [alt.Tooltip("date:T", title="Date", format="%d %b %Y"),
                alt.Tooltip("point:Q", title="Expected enrollments", format=".6f"),
                alt.Tooltip("lower:Q", title="Lower bound"), alt.Tooltip("upper:Q", title="Upper bound"),
                alt.Tooltip("interval_status:N", title="Interval status")]
    area = alt.Chart(valid).mark_area(color="#93c5fd", opacity=.28).encode(
        x=x, y=alt.Y("lower:Q", title="Enrollments"), y2="upper:Q", detail="band_segment:N", tooltip=tooltips)
    rule = alt.Chart(pd.DataFrame({"date": [pd.Timestamp(cutoff)]})).mark_rule(color="#94a3b8", strokeDash=[4, 4]).encode(
        x=x, tooltip=[alt.Tooltip("date:T", title="Data cutoff", format="%d %b %Y")])
    points = alt.Chart(daily).mark_point(filled=True, color=BLUE, size=70 if len(daily) == 1 else 22).encode(
        x=x, y=alt.Y("point:Q", title="Enrollments"), tooltip=tooltips)
    layers = [area, lines, rule]
    if len(daily) == 1:
        layers.append(alt.Chart(valid).mark_rule(color=BLUE, strokeWidth=4, opacity=.5).encode(
            x=x, y=alt.Y("lower:Q", title="Enrollments"), y2="upper:Q", tooltip=tooltips))
    layers.append(points)
    return finish(alt.layer(*layers))


def weekly_chart(weekly):
    frame = weekly.copy()
    frame["week"] = [f"Week {i + 1}" + (f" · {row.covered_days} days" if row.partial else "") for i, row in enumerate(frame.itertuples())]
    x = alt.X("week:N", sort=None, title="Forecast week", axis=alt.Axis(labelAngle=0))
    tooltips = [alt.Tooltip("start_date:N", title="From"), alt.Tooltip("end_date:N", title="To"),
                alt.Tooltip("covered_days:Q", title="Covered days"), alt.Tooltip("partial:N", title="Partial week"),
                alt.Tooltip("point_sum:Q", title="Expected enrollments", format=".6f"),
                alt.Tooltip("interval_status:N", title="Interval status")]
    bars = alt.Chart(frame).mark_bar(color=BLUE, cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=34).encode(
        x=x, y=alt.Y("point_sum:Q", title="Enrollments"), tooltip=tooltips)
    valid = frame.loc[frame.lower.notna() & frame.upper.notna()]
    bounds = alt.Chart(valid).mark_rule(color="#0f172a", strokeWidth=3).encode(
        x=x, y="lower:Q", y2="upper:Q", tooltip=tooltips + [alt.Tooltip("lower:Q", title="Lower bound"), alt.Tooltip("upper:Q", title="Upper bound")])
    return finish(alt.layer(bars, bounds))
