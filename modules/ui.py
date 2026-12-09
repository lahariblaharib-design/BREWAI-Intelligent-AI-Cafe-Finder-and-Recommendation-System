"""
modules/ui.py
-------------
Shared user-interface helpers: page names, CSS loading, KPI cards, cafe cards and the
favourite button. Keeping them here avoids repeating the same HTML in every page.
"""
import html
from pathlib import Path

import streamlit as st

from database import add_favourite, get_favourite_ids, remove_favourite, to_list

# Names used by the sidebar menu (app.py) and by the "go to page" buttons.
PAGE_HOME = "🏠 Home"
PAGE_SEARCH = "🔍 Smart Cafe Finder"
PAGE_LISTINGS = "📋 Cafe Listings"
PAGE_COMPARE = "⚖️ Compare Cafes"
PAGE_FAVOURITES = "❤️ Favourites"
PAGE_ADD = "➕ Add a Cafe"
PAGE_DASHBOARD = "📊 Analytics Dashboard"

# Allowed option lists used by the forms.
AMBIENCES = ["Peaceful", "Modern", "Casual", "Outdoor"]
PURPOSES = ["Studying", "Working", "Friends Meetup", "Date", "Family Outing"]
FOODS = ["Coffee", "Tea", "Snacks", "Desserts", "Fast Food"]
FACILITIES = ["Wi-Fi", "Charging Points", "Parking", "Outdoor Seating"]

# emoji + two gradient colours for the picture area of a card (no image files => no broken images)
AMBIENCE_STYLE = {
    "Peaceful": ("🌿", "#E3EBD7", "#C3D6AE"),
    "Modern": ("💻", "#E7E2DC", "#CFC3B5"),
    "Casual": ("☕", "#F6E6CF", "#E8C79A"),
    "Outdoor": ("🌳", "#DDEBDD", "#B6D4C0"),
}

CSS_PATH = Path(__file__).resolve().parent.parent / "assets" / "style.css"


def esc(value):
    """Escape text before putting it inside HTML (protects against broken layout / injection)."""
    return html.escape(str(value))


def inject_css():
    css = CSS_PATH.read_text(encoding="utf-8") if CSS_PATH.exists() else ""
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def goto(page):
    """Callback for buttons that switch the sidebar page."""
    st.session_state["nav"] = page


def page_header(title, subtitle=""):
    st.markdown(f'<div class="page-title">{esc(title)}</div><div class="page-sub">{esc(subtitle)}</div>',
                unsafe_allow_html=True)


def demo_notice():
    st.markdown('<div class="demo-note">ℹ️ <b>Demo data notice:</b> cafes marked <b>DEMO DATA</b> are fictional '
                'sample records made for this academic project. Their names, ratings, prices and locations are '
                'not verified and are not fetched from Google Maps or any live source.</div>',
                unsafe_allow_html=True)


def kpi_card(icon, value, label):
    st.markdown(f'<div class="kpi"><div class="icon">{icon}</div><div class="value">{esc(value)}</div>'
                f'<div class="label">{esc(label)}</div></div>', unsafe_allow_html=True)


def chips(items, css="chip"):
    return "".join(f'<span class="{css}">{esc(i)}</span>' for i in items)


def cafe_card_html(row, score=None, reasons=None):
    """Build the HTML of one cafe card. (No blank lines / indentation: Markdown would treat them as code.)"""
    emoji, c1, c2 = AMBIENCE_STYLE.get(row["ambience"], ("☕", "#EFE3D0", "#D9BE9A"))
    badge = ('<span class="demo-badge">DEMO DATA</span>' if int(row["is_demo"])
             else '<span class="user-badge">USER ADDED</span>')
    score_html = ""
    if score is not None:
        score_html = (f'<span class="score-badge">{score:.1f}% match</span>')
    parts = [
        '<div class="cafe-card">',
        f'<div class="cafe-img" style="background:linear-gradient(135deg,{c1},{c2});">{emoji}{badge}{score_html}</div>',
        '<div class="cafe-body">',
        f'<div class="cafe-name">{esc(row["name"])}</div>',
        f'<div class="cafe-meta">📍 {esc(row["location"])} &nbsp;•&nbsp; ⭐ {float(row["rating"]):.1f} '
        f'&nbsp;•&nbsp; ₹{int(row["avg_price"])} avg. for one</div>',
        f'<div class="cafe-desc">{esc(row["description"])}</div>',
        f'<div class="group-label">Ambience</div>{chips([row["ambience"]])}',
        f'<div class="group-label">Food</div>{chips(to_list(row["food_categories"]))}',
        f'<div class="group-label">Facilities</div>{chips(to_list(row["facilities"]) or ["None listed"])}',
    ]
    if score is not None:
        parts.append(f'<div class="score-bar"><div class="score-fill" style="width:{min(max(score, 0), 100):.0f}%"></div></div>')
    if reasons:
        parts.append('<div class="group-label">Why recommended</div><ul class="reasons">'
                     + "".join(f"<li>{esc(r)}</li>" for r in reasons) + "</ul>")
    parts.append("</div></div>")
    return "".join(parts)


def toggle_favourite(cafe_id):
    """Button callback: add the cafe to favourites, or remove it if already saved."""
    if cafe_id in get_favourite_ids():
        remove_favourite(cafe_id)
        st.toast("Removed from favourites", icon="💔")
    else:
        add_favourite(cafe_id)
        st.toast("Saved to favourites", icon="❤️")


def render_cafes(df, key_prefix, cols=3, show_scores=False):
    """Show a DataFrame of cafes as a grid of cards, each with a favourite button."""
    fav_ids = get_favourite_ids()
    rows = [row for _, row in df.iterrows()]
    for start in range(0, len(rows), cols):
        columns = st.columns(cols)
        for column, row in zip(columns, rows[start:start + cols]):
            cafe_id = int(row["id"])
            with column:
                score = float(row["score"]) if show_scores else None
                reasons = list(row["reasons"]) if show_scores else None
                st.markdown(cafe_card_html(row, score, reasons), unsafe_allow_html=True)
                label = "💔 Remove from favourites" if cafe_id in fav_ids else "❤️ Save to favourites"
                st.button(label, key=f"{key_prefix}_fav_{cafe_id}", on_click=toggle_favourite, args=(cafe_id,))
