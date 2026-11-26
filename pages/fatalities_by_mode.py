"""Explore reported city fatalities by mode using the processed 2024 table."""
from html import escape
from textwrap import wrap

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_loader import load_csv, read_uploaded_csv
from src.style import TEAL, style_chart, page_header


REQUIRED = ["city", "year", "mode", "persons_killed"]


# 1. Load the existing processed CSV, or a matching optional upload.
filters_panel = st.sidebar.container(key="mode_filters")
with st.sidebar.expander("Use your own processed data"):
    st.caption("A city-by-mode CSV with the same columns as the project dataset.")
    upload = st.file_uploader("Fatalities by mode CSV", type="csv", key="mode_upload")

try:
    data = read_uploaded_csv(upload.getvalue()) if upload else load_csv("city_fatalities_by_mode_2024.csv")
except (OSError, ValueError, pd.errors.ParserError) as error:
    st.error(f"Could not read the processed mode CSV: {error}")
    st.stop()

missing = [column for column in REQUIRED if column not in data.columns]
if missing:
    st.error("Missing required columns: " + ", ".join(missing))
    st.stop()
if data.empty or data[["city", "year", "mode"]].isna().any().any():
    st.error("The processed table needs city names, years and mode categories.")
    st.stop()
if not pd.api.types.is_numeric_dtype(data["year"]) or not pd.api.types.is_numeric_dtype(data["persons_killed"]):
    st.error("Year and persons_killed must be numeric in the processed table.")
    st.stop()
data = data[data["year"].eq(2024)].copy()
if data.empty:
    st.error("This page requires reported mode counts for 2024.")
    st.stop()
if data.duplicated(["city", "year", "mode"]).any():
    st.error("Use one row per city, year and mode in the processed table.")
    st.stop()
if (data["persons_killed"] < 0).any():
    st.error("Reported fatality counts cannot be negative.")
    st.stop()


# 2. Compact sidebar filters; the heatmap limit does not restrict the KPIs or export.
cities = sorted(data["city"].unique().tolist())
modes = sorted(data["mode"].unique().tolist())
with filters_panel:
    st.markdown("#### :material/tune: Filter your view")
    st.badge("Reporting year: 2024", icon=":material/calendar_today:", color="green")
    city_scope = st.selectbox("City coverage", ["All listed cities", "Choose cities"], key="mode_city_scope")
    if city_scope == "Choose cities":
        selected_cities = st.multiselect("Cities", cities, default=cities[:1], key="mode_cities")
    else:
        selected_cities = cities
    mode_scope = st.selectbox("Mode coverage", ["All reported modes", "Choose modes"], key="mode_scope")
    if mode_scope == "Choose modes":
        defaults = ["Pedestrians", "Two-wheelers"]
        defaults = [name for name in defaults if name in modes] or modes[:1]
        selected_modes = st.multiselect("Reported modes", modes, default=defaults, key="mode_categories")
    else:
        selected_modes = modes
    st.divider()
    display_as = st.radio("Mode chart displays", ["Count", "Share (%)"], horizontal=True, key="mode_display")
    heatmap_limit = st.select_slider("Cities in heatmap", options=[5, 10, 15, 20], value=15, key="mode_heatmap_limit")
    st.caption("The heatmap ranks cities by fatalities in the selected modes. KPIs use the entire selection.")

if not selected_cities:
    st.info("Select at least one city in the sidebar.")
    st.stop()
if not selected_modes:
    st.info("Select at least one reported mode in the sidebar.")
    st.stop()

filtered = data[data["city"].isin(selected_cities) & data["mode"].isin(selected_modes)].copy()
if filtered.empty:
    st.info("No reported rows match this combination of cities and modes.")
    st.stop()


# 3. Summaries. Missing city-mode observations remain unavailable, not zero.
complete = len(filtered) == len(selected_cities) * len(selected_modes) and filtered["persons_killed"].notna().all()
total_killed = filtered["persons_killed"].sum() if complete else None
mode_summary = filtered.groupby("mode")["persons_killed"].agg(
    lambda values: values.sum(min_count=len(selected_cities))
).reindex(selected_modes).rename_axis("mode").reset_index()
mode_summary = mode_summary.sort_values("persons_killed", ascending=False, na_position="last")
if total_killed is not None and total_killed > 0:
    mode_summary["share_pct"] = (mode_summary["persons_killed"] / total_killed * 100).round(2)
else:
    mode_summary["share_pct"] = float("nan")

leaders = mode_summary.iloc[0:0]
if complete and total_killed > 0:
    leaders = mode_summary[mode_summary["persons_killed"].eq(mode_summary["persons_killed"].max())]


# 4. Heading and three KPI cards. No year-over-year delta: this table covers one year.
page_header(
    "Fatalities by mode",
    "Explore reported fatalities across listed cities and mode categories.",
    [("2024", "calendar_today"), (f"{len(selected_cities)} selected cities", "location_city"),
     (f"{len(selected_modes)} selected modes", "two_wheeler")],
    "two_wheeler", "mode_hero",
)
st.caption("Listed cities only. These are fatality counts, not measures of mode-specific risk.")
first, second, third = st.columns(3)
with first:
    st.metric("People killed | 2024", "N/A" if total_killed is None else f"{total_killed:,.0f}",
              icon=":material/heart_broken:")
with second:
    if leaders.empty:
        leader_label = "No fatalities" if complete and total_killed == 0 else "N/A"
    elif len(leaders) > 1:
        leader_label = f"Tie ({len(leaders)} modes)"
    else:
        leader_label = str(leaders.iloc[0]["mode"])
    short_labels = {
        "Cars, taxis, vans and LMVs": "Cars / LMVs",
        "Other NMT, including e-rickshaws": "Other NMT",
    }
    st.metric("Leading reported mode", short_labels.get(leader_label, leader_label),
              icon=":material/two_wheeler:", help=leader_label)
    if not leaders.empty and len(leaders) == 1:
        st.caption(f"{leaders.iloc[0]['share_pct']:.1f}% of fatalities in the selected modes and cities.")
with third:
    st.metric("Cities included", f"{filtered['city'].nunique():,}", icon=":material/location_city:")
if not complete:
    st.warning("Some selected city-mode observations are missing or unavailable. "
               "The total and leading-mode KPI are unavailable; incomplete aggregates are left blank.")


# 5. Full-width comparison of modes, switchable between counts and shares.
with st.container(border=True, key="mode_ranking_card"):
    st.subheader(":material/bar_chart: Fatalities by reported mode")
    value_column = "persons_killed" if display_as == "Count" else "share_pct"
    value_label = "People killed" if display_as == "Count" else "Share of selected fatalities (%)"
    st.caption("Each share uses fatalities in the currently selected cities and modes as its denominator.")
    chart_data = mode_summary.dropna(subset=[value_column]).sort_values(value_column)
    if chart_data.empty:
        st.info("No values are available for this chart. Shares require a complete selection with a positive total.")
    else:
        fig = px.bar(chart_data, x=value_column, y="mode", orientation="h",
                     labels={value_column: value_label, "mode": ""},
                     hover_data={"persons_killed": ":,.0f", "share_pct": ":.2f"},
                     color_discrete_sequence=[TEAL])
        style_chart(fig, max(330, len(chart_data) * 35 + 70))
        fig.update_xaxes(tickformat=",.0f" if display_as == "Count" else ".1f",
                         showgrid=True, gridcolor="#E8EDF2", rangemode="tozero")
        fig.update_yaxes(showgrid=False, categoryorder="array", categoryarray=chart_data["mode"].tolist())
        st.plotly_chart(fig, width="stretch", key="mode_comparison_chart")


# 6. Full-width heatmap. Rank cities by the selected modes; preserve missing cells.
city_totals = filtered.groupby("city")["persons_killed"].agg(
    lambda values: values.sum(min_count=len(selected_modes))
).dropna().sort_values(ascending=False)
top_cities = city_totals.head(heatmap_limit).index.tolist()
with st.container(border=True, key="mode_heatmap_card"):
    st.subheader(":material/grid_view: Cities and modes at a glance")
    st.caption(f"Up to {heatmap_limit} cities with the highest fatality counts in the selected modes. "
               "The heatmap always shows counts, regardless of the bar-chart setting.")
    if not top_cities:
        st.info("No cities have a complete set of values for the selected modes.")
    else:
        matrix = filtered.pivot(index="city", columns="mode", values="persons_killed")
        matrix = matrix.reindex(index=top_cities, columns=selected_modes).astype(float)
        fig = px.imshow(matrix, aspect="auto", origin="upper", zmin=0,
                        labels={"x": "Reported mode", "y": "City", "color": "People killed"},
                        color_continuous_scale=["#F0F8F6", "#A5D8D0", "#419E9F", "#14616E"])
        style_chart(fig, max(430, len(top_cities) * 29 + 170))
        fig.update_traces(xgap=2, ygap=2, hoverongaps=False,
                          hovertemplate="<b>%{y}</b><br>%{x}<br>People killed: %{z:,.0f}<extra></extra>")
        fig.update_xaxes(tickvals=selected_modes,
                         ticktext=["<br>".join(escape(line) for line in wrap(str(name), 17)) for name in selected_modes],
                         tickangle=-25, showgrid=False, side="bottom")
        fig.update_yaxes(showgrid=False, title_text="")
        fig.update_layout(coloraxis_colorbar=dict(title="People killed", thickness=12, len=0.8))
        st.plotly_chart(fig, width="stretch", key="mode_city_heatmap")


# 7. Insights and download reflect all filtered records, not only the heatmap cities.
if not leaders.empty and len(leaders) == 1:
    leader = leaders.iloc[0]
    st.info(f"{leader['mode']} accounted for {leader['persons_killed']:,.0f} reported fatalities "
            f"({leader['share_pct']:.1f}% of the selected total) across the selected cities in 2024.",
            icon=":material/lightbulb:")
elif len(leaders) > 1:
    st.info("Several selected modes share the highest reported fatality count: " + ", ".join(leaders["mode"]) + ".",
            icon=":material/lightbulb:")
elif complete and total_killed == 0:
    st.info("The selected city-mode rows report zero fatalities. A leading mode and percentage shares are undefined.",
            icon=":material/info:")

with st.expander("View filtered data and export"):
    export = filtered.sort_values(["city", "mode"])
    st.caption("All matching city-mode rows. The heatmap's city limit does not restrict this table or download.")
    st.dataframe(export, hide_index=True, width="stretch")
    st.download_button("Download filtered fatalities", export.to_csv(index=False).encode("utf-8-sig"),
                       file_name="city_fatalities_by_mode_2024_filtered.csv", mime="text/csv",
                       icon=":material/download:", type="primary")
with st.expander("Sources and metric definitions"):
    st.markdown("""
    - **Input:** `city_fatalities_by_mode_2024.csv`, created by your preprocessing notebook.
    - **Original source:** `road-accidents-2024-cities-fatalities-mode.csv`.
    - **Reporting period:** 2024. This table does not support a year-over-year comparison.
    - **Scope:** reported mode categories within the listed cities. City labels are retained from this source.
    - **Share:** fatalities in a mode divided by total fatalities across the selected cities and modes, multiplied by 100.
    - **Heatmap:** cities ranked by fatality counts across selected modes; the colour shows counts.
    - **Missing observations:** remain unavailable. A missing city-mode row is not interpreted as zero fatalities.
    - **Interpretation:** counts and shares do not measure individual risk; mode-specific exposure data is not included.
    """)
