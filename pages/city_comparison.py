"""Compare the listed cities in 2023 and 2024 using the processed CSV."""
import pandas as pd
import plotly.express as px
import streamlit as st
from src.data_loader import load_csv, read_uploaded_csv
from src.style import TEAL, CORAL, style_chart, page_header

METRICS = {"Accidents": "accidents", "People killed": "persons_killed", "People injured": "persons_injured"}
ICONS = {"Accidents": "car_crash", "People killed": "heart_broken", "People injured": "healing"}
REQUIRED = ["city", "year", *METRICS.values()]

def total(frame, column):
    if frame.empty or frame[column].isna().any():
        return None
    return frame[column].sum()

# 1. Use the existing processed city CSV, or an optional matching upload.
filters_panel = st.sidebar.container(key="city_filters")
with st.sidebar.expander("Use your own processed data"):
    st.caption("A city CSV with the same columns as the project dataset.")
    upload = st.file_uploader("City data CSV", type="csv", key="city_upload")
try:
    data = read_uploaded_csv(upload.getvalue()) if upload else load_csv("city_trends_2023_2024.csv")
except (OSError, ValueError, pd.errors.ParserError) as error:
    st.error(f"Could not read the processed city CSV: {error}")
    st.stop()
missing = [column for column in REQUIRED if column not in data.columns]
if missing:
    st.error("Missing required columns: " + ", ".join(missing))
    st.stop()
if data.empty or data["city"].isna().any() or data["year"].isna().any():
    st.error("The city table needs city names and reporting years.")
    st.stop()
for column in ["year", *METRICS.values()]:
    if not pd.api.types.is_numeric_dtype(data[column]):
        st.error(f"The processed column '{column}' must be numeric.")
        st.stop()
if data.duplicated(["city", "year"]).any():
    st.error("Use one row per city and year in the processed table.")
    st.stop()
if (data[list(METRICS.values())] < 0).any().any():
    st.error("Reported counts cannot be negative.")
    st.stop()
data = data[data["year"].isin([2023, 2024])].copy()
if data.empty:
    st.error("This comparison needs reported city values for 2023 and/or 2024.")
    st.stop()

# 2. Compact filters. Top N affects charts only.
cities = sorted(data["city"].unique().tolist())
with filters_panel:
    st.markdown("#### :material/tune: Filter your view")
    st.badge("2023 to 2024", icon=":material/compare_arrows:", color="green")
    scope = st.selectbox("City coverage", ["All listed cities", "Choose cities"], key="city_scope")
    if scope == "Choose cities":
        selected_cities = st.multiselect("Cities", cities, default=cities[:1], key="city_places")
    else:
        selected_cities = cities
    st.divider()
    metric_label = st.selectbox("Chart metric", list(METRICS), index=0, key="city_metric")
    top_n = st.select_slider("Places in rankings", options=[5, 10, 15], value=10, key="city_top_n")
    change_display = st.radio("Show change as", ["Count", "Percent"], horizontal=True, key="city_change_display")
    st.caption("KPIs and exports use all selected cities. Rankings show Top N.")
if not selected_cities:
    st.info("Select at least one city in the sidebar.")
    st.stop()

metric = METRICS[metric_label]
filtered = data[data["city"].isin(selected_cities)].copy()
current = filtered[filtered["year"] == 2024].copy()
previous = filtered[filtered["year"] == 2023].copy()
same_coverage = set(current["city"]) == set(previous["city"]) == set(selected_cities)

# 3. Header and 2024 KPIs, with deltas for the same selected cities.
page_header("City comparison", "Compare reported accident outcomes across the listed cities, year by year.",
            [("2023 to 2024", "compare_arrows"), (f"{len(selected_cities)} selected cities", "location_city"),
             ("Reported counts", "bar_chart")], "location_city", "city_hero")
st.caption("Listed cities only. These totals are not the all-India totals.")
for card, (label, column) in zip(st.columns(3), METRICS.items()):
    now, before = total(current, column), total(previous, column)
    change = None
    if same_coverage and now is not None and before is not None and before > 0:
        change = (now - before) / before * 100
    with card:
        st.metric(f"{label} | 2024", "N/A" if now is None else f"{now:,.0f}",
                  delta=None if change is None else f"{change:+.1f}% vs 2023",
                  delta_color="inverse", icon=f":material/{ICONS[label]}:")
if not same_coverage:
    st.warning("Selected city coverage differs between years. KPI changes are omitted. "
               "Unavailable city-year values remain blank in the comparison table.")
st.caption("An omitted KPI change means a complete same-city comparison is unavailable or the 2023 denominator is zero.")

# 4. Build a comparison table without overwriting the processed file.
comparison = current.set_index("city")[list(METRICS.values())].add_suffix("_2024").join(
    previous.set_index("city")[list(METRICS.values())].add_suffix("_2023"), how="outer"
).reset_index()
for column in METRICS.values():
    comparison[f"{column}_change"] = comparison[f"{column}_2024"] - comparison[f"{column}_2023"]
    denominator = comparison[f"{column}_2023"].where(comparison[f"{column}_2023"] > 0)
    comparison[f"{column}_change_pct"] = (comparison[f"{column}_change"] / denominator * 100).round(2)

# 5. The latest-year ranking and the largest changes side by side.
left, right = st.columns(2)
with left, st.container(border=True, key="city_ranking_card"):
    st.subheader(f":material/leaderboard: Top {top_n} cities in 2024")
    st.caption(f"{metric_label} within the selected cities.")
    ranked = current.dropna(subset=[metric]).nlargest(top_n, metric).sort_values(metric)
    if ranked.empty:
        st.info("No 2024 ranking values are available.")
    else:
        fig = px.bar(ranked, x=metric, y="city", orientation="h",
                     labels={metric: metric_label, "city": ""}, color_discrete_sequence=[TEAL])
        style_chart(fig, max(380, len(ranked) * 30 + 65))
        fig.update_xaxes(tickformat=",.0f", showgrid=True, gridcolor="#E8EDF2")
        fig.update_yaxes(showgrid=False, categoryorder="array", categoryarray=ranked["city"].tolist())
        st.plotly_chart(fig, width="stretch", key="city_latest_ranking")
with right, st.container(border=True, key="city_change_card"):
    st.subheader(":material/compare_arrows: Largest changes since 2023")
    change_col = f"{metric}_change_pct" if change_display == "Percent" else f"{metric}_change"
    changes = comparison.dropna(subset=[change_col]).copy()
    changes["magnitude"] = changes[change_col].abs()
    changes = changes.nlargest(top_n, "magnitude").sort_values(change_col)
    st.caption(f"{metric_label}: Top {top_n} changes by magnitude, shown as {change_display.lower()}.")
    if changes.empty:
        st.info("No comparable values for this selection. Percent changes require a positive 2023 count.")
    else:
        changes["direction"] = changes[change_col].map(
            lambda value: "Increase" if value > 0 else "Decrease" if value < 0 else "No change"
        )
        axis_label = "Change (%)" if change_display == "Percent" else "Change in count"
        fig = px.bar(changes, x=change_col, y="city", orientation="h", color="direction",
                     color_discrete_map={"Increase": CORAL, "Decrease": TEAL, "No change": "#8797A4"},
                     labels={change_col: axis_label, "city": "", "direction": "Change"},
                     hover_data=[f"{metric}_2023", f"{metric}_2024"])
        style_chart(fig, max(380, len(changes) * 30 + 65))
        fig.update_layout(showlegend=True, legend=dict(orientation="h", y=1.12, title_text=""))
        fig.add_vline(x=0, line_color="#8595A5", line_width=1)
        fig.update_xaxes(tickformat=",.1f" if change_display == "Percent" else ",.0f", showgrid=True, gridcolor="#E8EDF2")
        fig.update_yaxes(showgrid=False, categoryorder="array", categoryarray=changes["city"].tolist())
        st.plotly_chart(fig, width="stretch", key="city_changes")

# 6. Insights respond to the selected metric and cities.
comparable = comparison.dropna(subset=[f"{metric}_change"])
if not comparable.empty:
    leader = comparable.sort_values([f"{metric}_change", "city"], ascending=[False, True]).iloc[0]
    biggest = leader[f"{metric}_change"]
    if biggest > 0:
        note = f"{leader['city']} had the largest increase in {metric_label.lower()} among selected cities: {biggest:,.0f} more in 2024 than in 2023."
    elif biggest == 0:
        note = f"No selected city recorded an increase in {metric_label.lower()}; {leader['city']} was unchanged between 2023 and 2024."
    else:
        note = f"All selected cities with a valid comparison recorded fewer {metric_label.lower()} in 2024 than in 2023."
    st.info(note, icon=":material/lightbulb:")

# 7. Export all selected city comparisons, including the three outcome measures.
with st.expander("View comparison data and export"):
    export = comparison.sort_values("city")
    columns = ["city", f"{metric}_2023", f"{metric}_2024", f"{metric}_change", f"{metric}_change_pct"]
    preview = export[columns].rename(columns={
        f"{metric}_2023": f"{metric_label} 2023", f"{metric}_2024": f"{metric_label} 2024",
        f"{metric}_change": "Count change", f"{metric}_change_pct": "Change (%)",
    })
    st.caption("The preview follows the chart metric. The download includes all three measures for every selected city.")
    st.dataframe(preview, hide_index=True, width="stretch")
    st.download_button("Download city comparisons", export.to_csv(index=False).encode("utf-8-sig"),
                       file_name="city_comparison_2023_2024.csv", mime="text/csv", icon=":material/download:", type="primary")
with st.expander("Sources and metric definitions"):
    st.markdown("""
    - **Input:** `city_trends_2023_2024.csv`, produced by your preprocessing notebook.
    - **Original source:** `road-accidents-2024-cities-accidents-fatalities.csv`.
    - **Scope:** the listed cities, not every city or the whole of India.
    - **Count change:** 2024 count minus 2023 count. Negative means fewer reported events or people.
    - **Percent change:** count change divided by the 2023 count, multiplied by 100. Blank when 2023 is zero or unavailable.
    - **Rankings:** Top N changes the charts only; KPIs and downloads include all selected cities.
    - **Interpretation:** counts show recorded burden. The dataset does not include population or traffic exposure denominators.
    """)
