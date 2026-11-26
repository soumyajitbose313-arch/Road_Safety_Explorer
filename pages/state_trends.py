"""State trends. Start the dashboard with: streamlit run app.py."""
import pandas as pd
import plotly.express as px
import streamlit as st
from src.data_loader import load_csv, read_uploaded_csv
from src.style import TEAL, CORAL, style_chart, page_header

METRICS = {"Accidents": "accidents", "People killed": "persons_killed", "People injured": "persons_injured"}
REQUIRED = ["state", "year", *METRICS.values()]

def total(frame, column):
    # Keep missing data visible instead of producing a partial KPI total.
    if frame.empty or frame[column].isna().any():
        return None
    return frame[column].sum()

def comparable_change(current, previous, column, selected_states):
    selected = set(selected_states)
    if set(current["state"]) != selected or set(previous["state"]) != selected:
        return None
    now, before = total(current, column), total(previous, column)
    if now is None or before is None or before == 0:
        return None
    return (now - before) / before * 100

# 1. Read the already processed data. An optional upload replaces it for this session.
filters_panel = st.sidebar.container(key="state_filters")
with st.sidebar.expander("Use your own processed data"):
    st.caption("A state CSV with the same columns as the project dataset.")
    upload = st.file_uploader("State data CSV", type="csv", key="state_upload")
try:
    data = read_uploaded_csv(upload.getvalue()) if upload else load_csv("state_road_accidents_2018_2024.csv")
except (OSError, ValueError, pd.errors.ParserError) as error:
    st.error(f"Could not read the processed state CSV: {error}")
    st.stop()

missing = [col for col in REQUIRED if col not in data.columns]
if missing:
    st.error("Missing required columns: " + ", ".join(missing))
    st.stop()
if data.empty or data["state"].isna().any() or data["year"].isna().any():
    st.error("The processed table needs state names and years.")
    st.stop()
for col in ["year", *METRICS.values()]:
    if not pd.api.types.is_numeric_dtype(data[col]):
        st.error(f"The processed column '{col}' must be numeric.")
        st.stop()
if (data["year"] % 1 != 0).any() or data.duplicated(["state", "year"]).any():
    st.error("Use whole years and one row per state/UT and year.")
    st.stop()
if (data[list(METRICS.values())] < 0).any().any():
    st.error("Reported counts cannot be negative.")
    st.stop()

# 2. Filters: the trend period and snapshot year have distinct roles.
years = sorted(data["year"].astype(int).unique().tolist())
states = sorted(data["state"].unique().tolist())
with filters_panel:
    st.markdown("#### :material/tune: Filter your view")
    st.caption("Choose a period and places to explore.")
    if len(years) > 1:
        start, end = st.slider("Trend period", years[0], years[-1], (years[0], years[-1]), step=1, key="state_period")
    else:
        start = end = years[0]
        st.caption(f"Reporting year: {start}")
    period_years = [year for year in years if start <= year <= end]
    if not period_years:
        st.info("No reporting years in this period. Widen the year range.")
        st.stop()
    snapshot_year = st.selectbox("Snapshot year", period_years, index=len(period_years) - 1, key="state_snapshot")
    scope = st.selectbox("State coverage", ["All states / UTs", "Choose states / UTs"], key="state_scope")
    if scope == "Choose states / UTs":
        selected_states = st.multiselect("States / UTs", states, default=states[:1], key="state_places")
    else:
        selected_states = states
    st.divider()
    metric_label = st.selectbox("Chart metric", list(METRICS), index=1, key="state_metric")
    top_n = st.select_slider("Places in rankings", options=[5, 10, 15], value=10, key="state_top_n")
    st.caption("Trend: selected period. KPIs and rankings: snapshot year.")
if not selected_states:
    st.info("Select at least one state or UT in the sidebar.")
    st.stop()
metric = METRICS[metric_label]
filtered = data[data["state"].isin(selected_states) & data["year"].between(start, end)].copy()
current = filtered[filtered["year"] == snapshot_year].copy()
previous = data[data["state"].isin(selected_states) & data["year"].eq(snapshot_year - 1)].copy()

# 3. Header and KPI cards.
page_header("State trends", "Explore reported road accidents, injuries and deaths across states and union territories.",
            [(f"{start} - {end}", "date_range"), (f"Snapshot {snapshot_year}", "calendar_today"),
             (f"{len(selected_states)} selected states / UTs", "public")], "trending_up", "state_hero")
st.caption(f"Trend: {start}–{end}  ·  Snapshot: {snapshot_year}  ·  "
           f"{current['state'].nunique()} of {len(selected_states)} selected states/UTs reported in the snapshot")
metric_icons = {"Accidents": "car_crash", "People killed": "heart_broken", "People injured": "healing"}
for card, (label, column) in zip(st.columns(3), METRICS.items()):
    value = total(current, column)
    change = comparable_change(current, previous, column, selected_states)
    with card:
        st.metric(f"{label} · {snapshot_year}", "N/A" if value is None else f"{value:,.0f}",
                  delta=None if change is None else f"{change:+.1f}% vs {snapshot_year - 1}",
                  delta_color="inverse", icon=f":material/{metric_icons[label]}:")
counts = filtered.groupby("year")["state"].nunique()
if len(counts) < end - start + 1 or counts.empty or counts.min() < len(selected_states):
    st.warning("Some selected states/UTs have no row in one or more years. Trend totals use available "
               "records only. Missing records are not zero. KPI changes are omitted when the selected "
               "coverage differs between years.")
st.caption("An omitted KPI change means the previous-year comparison is unavailable or has a zero denominator.")

# 4. Trend chart. Missing whole years are gaps instead of zero counts.
yearly = filtered.groupby("year")[list(METRICS.values())].agg(
    lambda values: values.sum(min_count=len(values))
).reset_index()
coverage = filtered.groupby("year")["state"].nunique().rename("states_reporting")
yearly = yearly.merge(coverage, left_on="year", right_index=True)
yearly = yearly.set_index("year").reindex(range(start, end + 1)).rename_axis("year").reset_index()
with st.container(border=True, key="state_trend_card"):
    st.subheader(f":material/show_chart: {metric_label} over time")
    st.caption("Annual totals within the selected states / UTs.")
    fig = px.line(yearly, x="year", y=metric, markers=True,
                  labels={"year": "Year", metric: metric_label, "states_reporting": "States / UTs reporting"},
                  hover_data={"states_reporting": True})
    style_chart(fig)
    fig.update_traces(line=dict(color=TEAL, width=3), marker=dict(size=7), connectgaps=False)
    fig.update_xaxes(dtick=1, tickformat="d")
    fig.update_yaxes(tickformat=",.0f", rangemode="tozero")
    st.plotly_chart(fig, width="stretch", key="state_trend_chart")

# 5. Rankings. Top N changes the charts, not the KPI scope or export.
left, right = st.columns(2)
with left, st.container(border=True, key="state_ranking_card"):
    st.subheader(f":material/leaderboard: Top {top_n} states / UTs")
    st.caption(f"{metric_label} in {snapshot_year} · selected places")
    ranking = current.dropna(subset=[metric]).nlargest(top_n, metric).sort_values(metric)
    if ranking.empty:
        st.info("No ranking values are available for this snapshot.")
    else:
        fig = px.bar(ranking, x=metric, y="state", orientation="h",
                     labels={metric: metric_label, "state": ""}, color_discrete_sequence=[TEAL])
        style_chart(fig, max(350, len(ranking) * 30 + 55))
        fig.update_xaxes(tickformat=",.0f", showgrid=True, gridcolor="#E8EDF2")
        fig.update_yaxes(showgrid=False, categoryorder="array", categoryarray=ranking["state"].tolist())
        st.plotly_chart(fig, width="stretch", key="state_count_ranking")
with right, st.container(border=True, key="state_severity_card"):
    st.subheader(":material/monitor_heart: Deaths per 100 accidents")
    st.caption(f"Reported deaths ÷ reported accidents × 100 · {snapshot_year}")
    current["deaths_per_100_accidents"] = (
        current["persons_killed"] / current["accidents"].where(current["accidents"] > 0) * 100
    ).round(2)
    severity = current.dropna(subset=["deaths_per_100_accidents"]).nlargest(
        top_n, "deaths_per_100_accidents").sort_values("deaths_per_100_accidents")
    if severity.empty:
        st.info("This measure needs available deaths and a positive accident count.")
    else:
        fig = px.bar(severity, x="deaths_per_100_accidents", y="state", orientation="h",
                     labels={"deaths_per_100_accidents": "Deaths per 100 accidents", "state": ""},
                     hover_data=["accidents", "persons_killed"], color_discrete_sequence=[CORAL])
        style_chart(fig, max(350, len(severity) * 30 + 55))
        fig.update_xaxes(showgrid=True, gridcolor="#E8EDF2")
        fig.update_yaxes(showgrid=False, categoryorder="array", categoryarray=severity["state"].tolist())
        st.plotly_chart(fig, width="stretch", key="state_severity_ranking")

# 6. Dynamic insight, filtered data and download.
if not current.empty and current[metric].notna().any():
    leader = current.dropna(subset=[metric]).sort_values([metric, "state"], ascending=[False, True]).iloc[0]
    st.info(f"In {snapshot_year}, {leader['state']} recorded {leader[metric]:,.0f} "
            f"{metric_label.lower()}, the highest count within the selected places.", icon=":material/lightbulb:")
with st.expander("View filtered data and export"):
    export = filtered.sort_values(["state", "year"])
    st.caption("All matching records for the selected states and trend period. Top N does not restrict this table.")
    st.dataframe(export, hide_index=True, width="stretch")
    st.download_button("Download filtered CSV", export.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"state_trends_{start}_{end}.csv", mime="text/csv", icon=":material/download:", type="primary")
with st.expander("Sources and metric definitions"):
    st.markdown("""
    - **Input:** `state_road_accidents_2018_2024.csv`, created by your preprocessing notebook.
    - **Original source:** `cases-reported-persons-injured-and-died.csv`, restricted to Road Accidents.
    - **Uploads:** an optional processed CSV replaces the project file for this session.
    - **Counts:** reported accidents, people killed and injured. Higher counts do not establish higher risk.
    - **Severity:** deaths per 100 reported accidents, not the percentage of accidents that were fatal.
    - **Comparison:** KPIs use the snapshot year; changes use the previous year and the same selected states.
    - **Coverage:** missing state-year rows and boundary changes can affect comparisons across years.
    """)
    st.dataframe(yearly[["year", "states_reporting"]].rename(
        columns={"states_reporting": "States / UTs reporting"}), hide_index=True)
