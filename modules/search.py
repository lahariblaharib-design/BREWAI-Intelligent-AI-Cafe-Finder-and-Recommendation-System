"""Module 2 - Smart Cafe Finder (the form). Module 3 - the AI engine is in recommendation.py."""
import pandas as pd
import plotly.express as px
import streamlit as st

from database import get_cafes_df
from modules import ui
from recommendation import WEIGHTS, recommend_cafes


def render():
    ui.page_header("🔍 Smart Cafe Finder", "Tell us what you are looking for - the AI ranks the best cafes for you.")
    df = get_cafes_df()
    if df.empty:
        st.warning("There are no cafes in the database yet. Please add a cafe first.")
        return

    locations = ["Any"] + sorted(df["location"].unique())
    max_price = int(max(1500, df["avg_price"].max()))

    with st.form("finder_form"):
        left, right = st.columns(2)
        with left:
            location = st.selectbox("📍 Preferred location", locations)
            use_budget = st.checkbox("Apply budget range", value=True)
            budget = st.slider("💰 Budget per person (₹)", 0, max_price, (150, 500), step=50)
            ambience = st.multiselect("🎨 Preferred ambience", ui.AMBIENCES)
            purposes = st.multiselect("🎯 Purpose of visit", ui.PURPOSES)
        with right:
            foods = st.multiselect("🍽️ Food preference", ui.FOODS)
            facilities = st.multiselect("🔌 Required facilities", ui.FACILITIES)
            keywords = st.text_input("💬 Anything else? (optional)", max_chars=100,
                                     placeholder="e.g. quiet, cheesecake, filter coffee, rooftop")
            top_n = st.selectbox("Number of results", [3, 5, 10], index=1)
        submitted = st.form_submit_button("Recommend Cafes")

    if submitted:
        prefs = {"location": location, "budget": budget if use_budget else None, "ambience": ambience,
                 "purposes": purposes, "foods": foods, "facilities": facilities, "keywords": keywords}
        # store results so they stay visible when a favourite button reruns the page
        st.session_state["search_results"] = recommend_cafes(df, prefs, top_n)
        st.session_state["search_has_prefs"] = bool(
            location != "Any" or use_budget or ambience or purposes or foods or facilities or keywords.strip())

    results = st.session_state.get("search_results")
    if results is None or results.empty:
        if submitted:
            st.error("No cafes could be ranked. Please try different preferences.")
        else:
            st.info("Fill in the form and press **Recommend Cafes**.")
        return

    st.success(f"Found {len(results)} matching cafes. Highest match first.")
    if not st.session_state.get("search_has_prefs"):
        st.info("No preferences were chosen, so cafes are ranked by rating only.")
    ui.demo_notice()
    ui.render_cafes(results, "search", cols=2, show_scores=True)

    # ---- explain the maths (useful in the viva) ----
    with st.expander("📐 How were these scores calculated?"):
        st.write("Score = TF-IDF/cosine similarity + budget + location + facilities + rating, each multiplied by a "
                 f"weight ({', '.join(f'{k} {v}' for k, v in WEIGHTS.items())}). Parts you leave empty are "
                 "switched off and the rest is re-scaled to 100.")
        table = results[["name", "pts_text", "pts_budget", "pts_location", "pts_facilities", "pts_rating", "score"]]
        table.columns = ["Cafe", "Text similarity", "Budget", "Location", "Facilities", "Rating", "Total score"]
        st.dataframe(table, hide_index=True)
    fig = px.bar(results.iloc[::-1], x="score", y="name", orientation="h", range_x=[0, 100],
                 labels={"score": "Match score", "name": ""}, color_discrete_sequence=["#6F4E37"])
    fig.update_layout(height=60 + 45 * len(results), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig)
