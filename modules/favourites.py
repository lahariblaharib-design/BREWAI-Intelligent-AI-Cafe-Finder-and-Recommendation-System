"""Module 6 - Favourite cafes (stored in SQLite, so they survive restarts)."""
import streamlit as st

from database import get_favourites_df
from modules import ui


def render():
    ui.page_header("❤️ Favourite Cafes", "Cafes you saved. Press the button on a card to remove it.")
    df = get_favourites_df()
    if df.empty:
        st.info("You have no favourite cafes yet. Press **Save to favourites** on any cafe card.")
        st.button("Browse cafes", on_click=ui.goto, args=(ui.PAGE_LISTINGS,))
        return
    st.caption(f"You have {len(df)} favourite cafe(s).")
    ui.render_cafes(df, "fav")
