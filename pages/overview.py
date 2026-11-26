"""Landing page: project questions, dataset coverage and calculated findings."""
import pandas as pd
import streamlit as st

from src.data_loader import load_csv


try:
    state = load_csv("state_road_accidents_2018_2024.csv")
    city = load_csv("city_trends_2023_2024.csv")
    mode = load_csv("city_fatalities_by_mode_2024.csv")
except (OSError, ValueError, pd.errors.ParserError) as error:
    st.error(f"Could not load the project datasets: {error}")
    st.stop()


# 1. Welcome and navigation. The overview always uses the bundled project CSVs.
with st.sidebar:
    st.caption("Start with the project overview, then open an analysis to filter and explore its data.")

with st.container(key="overview_hero"):
    intro, coverage = st.columns([1.65, 1], gap="large", vertical_alignment="center")
    with intro:
        st.title("Explore India's road safety data.")
        st.markdown(
            '<p class="overview-intro">Follow reported accident trends, compare city outcomes, '
            'and explore fatality patterns through three focused, interactive analyses.</p>',
            unsafe_allow_html=True,
        )
        with st.container(horizontal=True, gap="small"):
            if st.button("Explore state trends", icon=":material/trending_up:", type="primary", key="overview_start"):
                st.switch_page("pages/state_trends.py")
            if st.button("Compare cities", icon=":material/location_city:", key="overview_compare"):
                st.switch_page("pages/city_comparison.py")
    with coverage, st.container(key="overview_scope"):
        st.markdown("#### :material/dataset: Dataset coverage")
        st.markdown(
            f'<div class="coverage-row"><div class="coverage-label">STATE TRENDS</div>'
            f'<div class="coverage-value">{int(state.year.min())}–{int(state.year.max())}</div>'
            f'<div class="coverage-note">{len(state):,} state-year observations</div></div>'
            f'<div class="coverage-row"><div class="coverage-label">CITY COMPARISON</div>'
            f'<div class="coverage-value">{city.city.nunique()} listed cities</div>'
            f'<div class="coverage-note">{int(city.year.min())} and {int(city.year.max())}</div></div>'
            f'<div class="coverage-row"><div class="coverage-label">FATALITIES BY MODE</div>'
            f'<div class="coverage-value">{mode["mode"].nunique()} reported modes</div>'
            f'<div class="coverage-note">City-level counts for {int(mode.year.max())}</div></div>',
            unsafe_allow_html=True,
        )


# 2. Three project questions, each linking to its analysis page.
st.subheader("Choose your view")
st.caption("Each page answers a different question using its own reporting scope.")
cards = [
    ("State trends", "trending_up", "2018–2024", "Where is the reported burden concentrated, and how has it changed over time?", "pages/state_trends.py", "overview_state_card"),
    ("City comparison", "location_city", "2023 and 2024", "Which listed cities recorded the largest changes in accidents, injuries and deaths?", "pages/city_comparison.py", "overview_city_card"),
    ("Fatalities by mode", "two_wheeler", "2024", "How are reported fatalities distributed across cities and mode categories?", "pages/fatalities_by_mode.py", "overview_mode_card"),
]
for column, (title, icon, period, question, target, key) in zip(st.columns(3, gap="medium"), cards):
    with column, st.container(key=key):
        st.markdown(f"### :material/{icon}: {title}")
        st.caption(period)
        st.write(question)
        if st.button(f"Open {title.lower()}", icon=f":material/{icon}:", key=f"open_{key}", width="stretch"):
            st.switch_page(target)


# 3. Findings calculated from the current project CSVs, with explicit scope.
st.subheader("A few findings to start with")
st.caption("Unfiltered project data. These are descriptive observations, not explanations of cause.")
latest_state_year = int(state.year.max())
latest_state = state[state.year.eq(latest_state_year)].dropna(subset=["persons_killed"])
city_2023 = city[city.year.eq(2023)].set_index("city")
city_2024 = city[city.year.eq(2024)].set_index("city")
common_cities = city_2023.index.intersection(city_2024.index)
accidents_before = city_2023.loc[common_cities, "accidents"].sum(min_count=len(common_cities))
accidents_now = city_2024.loc[common_cities, "accidents"].sum(min_count=len(common_cities))
mode_2024 = mode[mode.year.eq(2024)]
mode_totals = mode_2024.groupby("mode").persons_killed.sum(min_count=1).sort_values(ascending=False)
mode_total = mode_2024.persons_killed.sum(min_count=len(mode_2024))

with st.container(key="overview_findings"):
    first, second, third = st.columns(3)
    with first:
        if not latest_state.empty:
            leader = latest_state.sort_values(["persons_killed", "state"], ascending=[False, True]).iloc[0]
            st.metric("State snapshot leader", leader["state"], icon=":material/public:")
            st.caption(f"{leader['persons_killed']:,.0f} people killed in {latest_state_year}; highest count among the reporting states/UTs.")
        else:
            st.metric("State snapshot", "N/A", icon=":material/public:")
    with second:
        if len(common_cities) and pd.notna(accidents_before) and accidents_before > 0 and pd.notna(accidents_now):
            change = (accidents_now - accidents_before) / accidents_before * 100
            st.metric("City accident change", f"{change:+.1f}%", icon=":material/compare_arrows:")
            st.caption(f"{accidents_now:,.0f} in 2024 versus {accidents_before:,.0f} in 2023 across the same {len(common_cities)} listed cities.")
        else:
            st.metric("Listed-city change", "N/A", icon=":material/compare_arrows:")
    with third:
        if not mode_totals.empty and pd.notna(mode_total) and mode_total > 0:
            top_mode = mode_totals.index[0]
            share = mode_totals.iloc[0] / mode_total * 100
            st.metric("Leading mode share", f"{share:.1f}%", icon=":material/two_wheeler:")
            st.caption(f"{top_mode}: {mode_totals.iloc[0]:,.0f} of {mode_total:,.0f} reported fatalities in the 2024 mode table.")
        else:
            st.metric("Largest mode share", "N/A", icon=":material/two_wheeler:")


# 4. Scope and methodology are available without adding more navigation pages.
with st.expander("Understand the data before comparing"):
    st.markdown("""
    - **Separate reporting scopes:** state totals and city totals overlap; do not add them together.
    - **Annual coverage:** the state table has fewer reporting places in 2018 and 2019. Missing rows are not zeros.
    - **Counts versus risk:** population, journeys and distance travelled are not included, so these counts do not establish individual risk.
    - **Sources:** three collected CSVs, prepared in the cleaning and preprocessing notebooks. Original publication links have not been recorded in this project.
    - **Page uploads:** optional uploads affect the analysis page where they are supplied. This overview uses the project CSVs.
    """)
