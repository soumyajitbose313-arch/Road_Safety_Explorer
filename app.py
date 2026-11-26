import streamlit as st
from src.style import apply_style

st.set_page_config(page_title="Road Safety Explorer", page_icon=":material/route:", layout="wide")
apply_style()
with st.sidebar:
    st.markdown("### :material/route: Road Safety Explorer")
    st.caption("India | Annual road accident reports")
page = st.navigation([
    st.Page("pages/overview.py", title="Overview", icon=":material/home:", default=True),
    st.Page("pages/state_trends.py", title="State trends", icon=":material/trending_up:", url_path="state-trends"),
    st.Page("pages/city_comparison.py", title="City comparison", icon=":material/location_city:", url_path="city-comparison"),
    st.Page("pages/fatalities_by_mode.py", title="Fatalities by mode", icon=":material/two_wheeler:", url_path="fatalities-by-mode"),
])
view_name = page.title.lower().replace(" ", "_")
# A distinct keyed container animates on page changes, not on filter reruns.
with st.container(key=f"page_view_{view_name}"):
    page.run()
