"""Shared colours and appearance for all dashboard pages."""
import streamlit as st

TEAL = "#137F88"
CORAL = "#BA5B56"

def apply_style():
    st.markdown("""
    <style>
    .stApp {
        background: radial-gradient(ellipse at 95% 0%, #DFF3F0 0%, transparent 42%),
                    radial-gradient(ellipse at 0% 80%, #F4ECE7 0%, transparent 35%), #F5F7FA;
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #F5FCFA 0%, #F9FBFC 55%);
        border-right: 1px solid #DFEAE7;
    }
    .block-container { max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem; }
    h1 { letter-spacing: -0.04em; }
    h2, h3 { letter-spacing: -0.02em; }
    [data-testid="stMetric"] {
        background: #FFFFFF; border: 1px solid #E3EAF0; border-radius: 14px;
        padding: 1.2rem; box-shadow: 0 5px 24px #21385008;
    }
    [data-testid="stMetricLabel"] { color: #617386; }
    [data-testid="stMetricValue"] { color: #1B2E40; }
    [data-testid="stMetric"] [data-testid="stIconMaterial"] { color: #137F88; }
    .st-key-state_hero, .st-key-city_hero, .st-key-mode_hero {
        padding: 1.6rem 1.7rem;
        border-radius: 20px;
        border: 1px solid #D6EAE5;
        background: linear-gradient(115deg, #FFFFFF 12%, #EFF9F5 70%, #DFF1EC 100%);
        box-shadow: 0 5px 24px #21385005;
    }
    .st-key-state_filters, .st-key-city_filters, .st-key-mode_filters {
        padding: 1rem;
        border: 1px solid #DAE8E3;
        border-radius: 16px;
        background: #FFFFFFD9;
        box-shadow: 0 5px 20px #21385005;
    }
    [data-testid="stSidebar"] div[data-baseweb="select"] > div {
        border-radius: 10px; border-color: #D7E5E0; background-color: #F7FBF9;
    }
    .st-key-state_trend_card, .st-key-state_ranking_card, .st-key-state_severity_card,
    .st-key-city_ranking_card, .st-key-city_change_card,
    .st-key-mode_ranking_card, .st-key-mode_heatmap_card {
        background: #FFFFFF; border-radius: 16px;
        border: 1px solid #E3EAF0; box-shadow: 0 5px 22px #21385006;
    }
    [data-testid="stVerticalBlockBorderWrapper"] > div { border-radius: 16px; }
    .road-eyebrow {
        color: #137F88; font-size: .75rem; font-weight: 600;
        text-transform: uppercase; letter-spacing: .14em; margin-bottom: .35rem;
    }
    [data-testid="stExpander"] { background: #FFFFFF; border-radius: 12px; }
    [data-testid="stAlert"] { border-radius: 12px; }
    /* Short page-entry transitions. Each route has its own animation name. */
    @keyframes enterOverview { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes enterStates { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes enterCities { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes enterModes { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
    .st-key-page_view_overview { animation: enterOverview 480ms cubic-bezier(.2,.7,.2,1) both; }
    .st-key-page_view_state_trends { animation: enterStates 420ms cubic-bezier(.2,.7,.2,1) both; }
    .st-key-page_view_city_comparison { animation: enterCities 420ms cubic-bezier(.2,.7,.2,1) both; }
    .st-key-page_view_fatalities_by_mode { animation: enterModes 420ms cubic-bezier(.2,.7,.2,1) both; }
    [data-testid="stButton"] button, [data-testid="stPageLink"] a,
    [data-testid="stSidebarNav"] a {
        transition: background-color 180ms ease, border-color 180ms ease, box-shadow 180ms ease;
    }
    [data-testid="stButton"] button:hover { box-shadow: 0 4px 12px #137F8818; }
    .st-key-overview_hero {
        padding: 2.1rem;
        border: 1px solid #CEE7DF;
        border-radius: 24px;
        background: radial-gradient(ellipse at 100% 0%, #D8EFE7 0%, transparent 55%),
                    linear-gradient(120deg, #FFFFFF 10%, #F4FBF8 100%);
        box-shadow: 0 12px 34px #21385007;
    }
    .st-key-overview_hero h1 { font-size: clamp(2.2rem, 3.6vw, 3.5rem); line-height: 1.1; }
    .st-key-overview_hero .overview-intro { color: #516879; font-size: 1.04rem; line-height: 1.75; max-width: 38rem; }
    .st-key-overview_scope { background: #FFFFFFC9; border-radius: 17px; padding: 1.2rem; border: 1px solid #DCECE5; }
    .coverage-row { padding: .7rem 0; border-bottom: 1px solid #E3EDE7; }
    .coverage-row:last-child { border-bottom: 0; }
    .coverage-label { color: #617386; font-size: .8rem; margin-bottom: .2rem; }
    .coverage-value { color: #1B2E40; font-size: 1.1rem; font-weight: 600; }
    .coverage-note { color: #617386; font-size: .8rem; }
    .st-key-overview_state_card, .st-key-overview_city_card, .st-key-overview_mode_card {
        padding: 1.15rem; border: 1px solid #DFE9E5; border-radius: 17px;
        background: #FFFFFF; min-height: 235px;
        box-shadow: 0 5px 18px #21385005;
        transition: transform 200ms ease, box-shadow 200ms ease, border-color 200ms ease;
    }
    .st-key-overview_state_card:hover, .st-key-overview_city_card:hover, .st-key-overview_mode_card:hover {
        transform: translateY(-4px); box-shadow: 0 12px 26px #137F8810; border-color: #AFD5C7;
    }
    .st-key-overview_state_card h3, .st-key-overview_city_card h3, .st-key-overview_mode_card h3 { font-size: 1.15rem; }
    .st-key-overview_findings [data-testid="stMetric"] { min-height: 150px; }
    .st-key-overview_findings [data-testid="stMetricValue"] { font-size: 1.7rem; }
    /* Motion is decorative; all content remains available with it disabled. */
    @media (prefers-reduced-motion: reduce) {
        [class*="st-key-page_view_"] { animation: none !important; }
        .st-key-overview_state_card, .st-key-overview_city_card, .st-key-overview_mode_card,
        [data-testid="stButton"] button, [data-testid="stPageLink"] a,
        [data-testid="stSidebarNav"] a { transition: none !important; }
        .st-key-overview_state_card:hover, .st-key-overview_city_card:hover, .st-key-overview_mode_card:hover { transform: none; }
    }
    @media(max-width: 640px) {
        .st-key-state_hero, .st-key-city_hero, .st-key-mode_hero { padding: 1rem; }
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .st-key-overview_hero { padding: 1.1rem; }
        .st-key-overview_state_card, .st-key-overview_city_card, .st-key-overview_mode_card { min-height: 0; }
    }
    </style>
    """, unsafe_allow_html=True)

def style_chart(fig, height=340):
    fig.update_layout(
        template="plotly_white", height=height, margin=dict(l=8, r=20, t=18, b=14),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", size=12, color="#1B2E40"),
        colorway=[TEAL], showlegend=False,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, automargin=True)
    fig.update_yaxes(gridcolor="#E8EDF2", zeroline=False, automargin=True)
    return fig


def page_header(title, description, badges, icon, key):
    """A shared hero panel built from native Streamlit elements."""
    with st.container(key=key):
        st.markdown('<div class="road-eyebrow">India / Road accident analytics</div>', unsafe_allow_html=True)
        st.title(f":material/{icon}: {title}")
        st.caption(description)
        with st.container(horizontal=True, gap="small"):
            for label, badge_icon in badges:
                st.badge(label, icon=f":material/{badge_icon}:", color="green")
