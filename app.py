"""
app.py - main file of BREWAI. Run it with:  streamlit run app.py
It sets up the page, creates the database, draws the sidebar menu and opens the chosen page.
"""
import streamlit as st

st.set_page_config(page_title="BREWAI - AI Cafe Finder", page_icon="☕", layout="wide")

from database import init_db                                              # noqa: E402
from modules import add_cafe, compare, dashboard, favourites, home, listings, search, ui  # noqa: E402

try:
    init_db()   # creates tables + demo data on first run
except Exception as err:   # shows a friendly message instead of a crash
    st.error(f"Could not open the database: {err}")
    st.stop()

ui.inject_css()

PAGES = {
    ui.PAGE_HOME: home.render,
    ui.PAGE_SEARCH: search.render,
    ui.PAGE_LISTINGS: listings.render,
    ui.PAGE_COMPARE: compare.render,
    ui.PAGE_FAVOURITES: favourites.render,
    ui.PAGE_ADD: add_cafe.render,
    ui.PAGE_DASHBOARD: dashboard.render,
}

st.session_state.setdefault("nav", ui.PAGE_HOME)

with st.sidebar:
    st.markdown('<div class="brand">☕ BREWAI</div><div class="brand-sub">Intelligent AI Cafe Finder</div>',
                unsafe_allow_html=True)
    st.radio("Navigation", list(PAGES), key="nav", label_visibility="collapsed")
    st.markdown('<div class="side-note">Sample cafes are fictional demo data. '
                'No internet, Google Maps or paid API is used.</div>', unsafe_allow_html=True)

PAGES[st.session_state["nav"]]()
