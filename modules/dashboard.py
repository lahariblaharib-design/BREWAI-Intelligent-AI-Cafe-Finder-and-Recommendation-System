"""Module 8 - Analytics Dashboard (Plotly charts)."""
import plotly.express as px
import streamlit as st

from database import get_cafes_df, to_list
from modules import ui

BROWNS = ["#4B2E1E", "#6F4E37", "#A9744F", "#C99A4B", "#D9BE9A", "#8A6F5A", "#E3D3BC"]


def _style(fig):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(t=50, b=20))
    return fig


def render():
    ui.page_header("📊 Analytics Dashboard", "Insights calculated from the cafes stored in the database.")
    df = get_cafes_df()
    if df.empty:
        st.warning("No data available. Add cafes to see the dashboard.")
        return

    c1, c2, c3 = st.columns(3)
    with c1:
        ui.kpi_card("🏪", len(df), "Total cafes")
    with c2:
        ui.kpi_card("⭐", f"{df['rating'].mean():.2f}", "Average rating")
    with c3:
        ui.kpi_card("💰", f"₹{df['avg_price'].mean():.0f}", "Average price")
    st.write("")

    left, right = st.columns(2)
    by_loc = df.groupby("location").size().reset_index(name="cafes").sort_values("cafes", ascending=False)
    with left:
        fig = px.bar(by_loc, x="location", y="cafes", title="Cafes by location", text="cafes",
                     labels={"location": "", "cafes": "Number of cafes"}, color_discrete_sequence=["#6F4E37"])
        st.plotly_chart(_style(fig))
    amb = df.groupby("ambience").size().reset_index(name="cafes")
    with right:
        fig = px.pie(amb, names="ambience", values="cafes", hole=0.45, title="Ambience distribution",
                     color_discrete_sequence=BROWNS)
        st.plotly_chart(_style(fig))

    left, right = st.columns(2)
    food = df["food_categories"].apply(to_list).explode().dropna()
    food = food.value_counts().reset_index()
    food.columns = ["category", "cafes"]
    with left:
        fig = px.bar(food, x="category", y="cafes", title="Food category distribution", text="cafes",
                     labels={"category": "", "cafes": "Number of cafes"}, color_discrete_sequence=["#C99A4B"])
        st.plotly_chart(_style(fig))
    avg_price = df.groupby("location")["avg_price"].mean().round(0).reset_index().sort_values("avg_price")
    with right:
        fig = px.bar(avg_price, x="avg_price", y="location", orientation="h", title="Average price by location (₹)",
                     labels={"avg_price": "₹", "location": ""}, color_discrete_sequence=["#A9744F"])
        st.plotly_chart(_style(fig))

    ui.demo_notice()
