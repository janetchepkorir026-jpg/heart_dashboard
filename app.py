"""Streamlit entry point: explicit three-page navigation."""
import streamlit as st

st.set_page_config(
    page_title="Framingham Heart Study Dashboard",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

overview_page = st.Page(
    "pages/1_Overview.py", title="Overview", icon="🏠", default=True
)
risk_page = st.Page(
    "pages/2_Risk_Factors.py", title="Risk Factors", icon="📊"
)
outcomes_page = st.Page(
    "pages/3_Outcomes_and_Trends.py", title="Outcomes & Trends", icon="❤️"
)

selected_page = st.navigation([overview_page, risk_page, outcomes_page], position="sidebar")
selected_page.run()
