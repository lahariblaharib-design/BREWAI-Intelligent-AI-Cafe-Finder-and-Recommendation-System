"""Module 4 - Cafe Listings with filters."""
import streamlit as st

from database import get_cafes_df
from modules import ui


def render():
    ui.page_header("📋 Cafe Listings", "Browse every cafe and narrow the list with filters.")
    df = get_cafes_df()
    if df.empty:
        st.warning("No cafes available. Add a cafe from the **Add a Cafe** page.")
        return
    ui.demo_notice()

    max_price = int(df["avg_price"].max())
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        locations = st.multiselect("📍 Location", sorted(df["location"].unique()))
    with c2:
        budget = st.slider("💰 Budget (₹)", 0, max_price, (0, max_price), step=10)
    with c3:
        ambience = st.multiselect("🎨 Ambience", ui.AMBIENCES)
    with c4:
        min_rating = st.slider("⭐ Minimum rating", 0.0, 5.0, 0.0, step=0.1)
    sort_by = st.selectbox("Sort by", ["Rating (high to low)", "Price (low to high)", "Name (A-Z)"])

    out = df[(df["avg_price"] >= budget[0]) & (df["avg_price"] <= budget[1]) & (df["rating"] >= min_rating)]
    if locations:
        out = out[out["location"].isin(locations)]
    if ambience:
        out = out[out["ambience"].isin(ambience)]

    if sort_by.startswith("Rating"):
        out = out.sort_values(["rating", "avg_price"], ascending=[False, True])
    elif sort_by.startswith("Price"):
        out = out.sort_values(["avg_price", "rating"], ascending=[True, False])
    else:
        out = out.sort_values("name")

    st.caption(f"Showing {len(out)} of {len(df)} cafes")
    if out.empty:
        st.info("No cafes match these filters. Try widening the budget or lowering the rating.")
        return
    ui.render_cafes(out, "list")
