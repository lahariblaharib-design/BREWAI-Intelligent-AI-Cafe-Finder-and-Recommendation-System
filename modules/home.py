"""Module 1 - Home page: welcome message, summary cards and quick navigation."""
import streamlit as st

from database import get_cafes_df
from modules import ui


def render():
    df = get_cafes_df()
    st.markdown('<div class="hero"><h1>☕ BREWAI</h1>'
                '<p><b>Welcome!</b> Your intelligent cafe finder and recommendation system.</p>'
                '<p>Tell BREWAI your area, budget, mood and food choices - it compares them with every cafe using '
                'machine learning (TF-IDF + cosine similarity) and ranks the best matches for you.</p></div>',
                unsafe_allow_html=True)
    ui.demo_notice()

    # ---- summary cards ----
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        ui.kpi_card("🏪", len(df), "Total cafes")
    with c2:
        ui.kpi_card("⭐", f"{df['rating'].mean():.2f}" if not df.empty else "N/A", "Average rating")
    with c3:
        ui.kpi_card("📍", df["location"].nunique() if not df.empty else 0, "Available locations")
    with c4:
        ui.kpi_card("💰", f"₹{df['avg_price'].mean():.0f}" if not df.empty else "N/A", "Average price")

    # ---- navigation cards ----
    st.markdown("### Explore BREWAI")
    features = [
        (ui.PAGE_SEARCH, "🔍 Smart Cafe Finder", "Enter your preferences and get AI-ranked cafes with reasons."),
        (ui.PAGE_LISTINGS, "📋 Cafe Listings", "Browse all cafes and filter by area, budget, ambience and rating."),
        (ui.PAGE_COMPARE, "⚖️ Compare Cafes", "Put 2-3 cafes side by side and see the differences."),
        (ui.PAGE_FAVOURITES, "❤️ Favourites", "Your saved cafes, stored permanently in SQLite."),
        (ui.PAGE_ADD, "➕ Add a Cafe", "Add your own cafe - it is instantly used by the AI engine."),
        (ui.PAGE_DASHBOARD, "📊 Analytics Dashboard", "Charts about locations, prices, ambience and food."),
    ]
    for start in range(0, len(features), 3):
        for col, (page, title, text) in zip(st.columns(3), features[start:start + 3]):
            with col:
                st.markdown(f'<div class="feature"><b>{title}</b><br><span>{text}</span></div>',
                            unsafe_allow_html=True)
                st.button("Open", key=f"home_open_{page}", on_click=ui.goto, args=(page,))

    # ---- top rated cafes ----
    if df.empty:
        st.info("No cafes found yet. Open **Add a Cafe** to create the first one.")
        return
    st.markdown("### ⭐ Top rated cafes")
    ui.render_cafes(df.sort_values(["rating", "avg_price"], ascending=[False, True]).head(3), "home")
