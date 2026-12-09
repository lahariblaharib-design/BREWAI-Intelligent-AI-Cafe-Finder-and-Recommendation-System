"""Module 7 - Add a Cafe. New cafes are saved in SQLite and used by the AI engine immediately."""
import re

import streamlit as st

from database import add_cafe, get_cafes_df
from modules import ui

NEW_AREA = "➕ New area (type below)"


def validate(name, location, price, rating, ambience, foods, description):
    """Return a list of error messages (empty list = all inputs are valid)."""
    errors = []
    if not (3 <= len(name) <= 60) or not re.search(r"[A-Za-z]", name):
        errors.append("Cafe name must be 3-60 characters and contain letters.")
    if not (2 <= len(location) <= 40) or not re.fullmatch(r"[A-Za-z0-9 .&'-]+", location):
        errors.append("Location must be 2-40 characters (letters, numbers, spaces).")
    if not (20 <= price <= 5000):
        errors.append("Average price must be between ₹20 and ₹5000.")
    if not (0 <= rating <= 5):
        errors.append("Rating must be between 0 and 5.")
    if ambience not in ui.AMBIENCES:
        errors.append("Please choose a valid ambience.")
    if not foods:
        errors.append("Select at least one food category.")
    if len(description) < 15:
        errors.append("Description must be at least 15 characters.")
    elif len(description) > 250:
        errors.append("Description must be at most 250 characters.")
    return errors


def render():
    ui.page_header("➕ Add a Cafe", "Add a new cafe. It will be saved permanently and used by the recommendation engine.")
    existing = sorted(get_cafes_df()["location"].unique())

    with st.form("add_cafe_form"):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Cafe name *", max_chars=60)
            area_choice = st.selectbox("Location *", existing + [NEW_AREA])
            new_area = st.text_input("New area name (only if you chose 'New area')", max_chars=40)
            price = st.number_input("Average price for one person (₹) *", min_value=0, max_value=5000, value=300, step=10)
            rating = st.slider("Rating *", 0.0, 5.0, 4.0, step=0.1)
        with c2:
            ambience = st.selectbox("Ambience *", ui.AMBIENCES)
            foods = st.multiselect("Food categories *", ui.FOODS)
            facilities = st.multiselect("Facilities", ui.FACILITIES)
            purposes = st.multiselect("Good for (purpose)", ui.PURPOSES)
        description = st.text_area("Short description *", max_chars=250, placeholder="Describe the cafe in 1-2 sentences.")
        submitted = st.form_submit_button("Save Cafe")

    if not submitted:
        return

    location = (new_area if area_choice == NEW_AREA else area_choice).strip().title()
    name = " ".join(name.split())
    errors = validate(name, location, int(price), float(rating), ambience, foods, description.strip())
    if errors:
        for message in errors:
            st.error(message)
        return

    ok, message = add_cafe({"name": name, "location": location, "avg_price": int(price), "rating": float(rating),
                            "ambience": ambience, "food_categories": foods, "facilities": facilities,
                            "purposes": purposes, "description": " ".join(description.split())})
    if ok:
        st.success(message + " It is now available in the recommendation engine.")
        st.session_state.pop("search_results", None)   # old results would not contain the new cafe
    else:
        st.error(message)
