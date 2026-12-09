"""Module 5 - Compare 2 or 3 cafes side by side and highlight differences."""
import plotly.express as px
import streamlit as st

from database import get_cafes_df, to_list
from modules import ui


def _list_cell(items, everyone_has):
    """Chips; items that NOT every selected cafe has are highlighted."""
    html = ""
    for item in items:
        css = "chip" if item in everyone_has else "chip chip-diff"
        html += f'<span class="{css}">{ui.esc(item)}</span>'
    return html or "<i>None</i>"


def render():
    ui.page_header("⚖️ Compare Cafes", "Select two or three cafes to compare them side by side.")
    df = get_cafes_df()
    if len(df) < 2:
        st.warning("At least two cafes are needed for a comparison.")
        return

    labels = {f"{r['name']} — {r['location']}": int(r["id"]) for _, r in df.iterrows()}
    chosen = st.multiselect("Choose 2 or 3 cafes", list(labels), max_selections=3)
    if len(chosen) < 2:
        st.info("Please select at least two cafes.")
        return

    sel = df.set_index("id").loc[[labels[c] for c in chosen]].reset_index()
    n = len(sel)

    food_sets = [set(to_list(x)) for x in sel["food_categories"]]
    fac_sets = [set(to_list(x)) for x in sel["facilities"]]
    common_food = set.intersection(*food_sets)
    common_fac = set.intersection(*fac_sets)

    cheapest = sel["avg_price"].idxmin()
    best_rated = sel["rating"].idxmax()
    most_fac = max(range(n), key=lambda i: len(fac_sets[i]))

    def row(label, cells, differs, best=None):
        tag = '<span class="tag-diff">differs</span>' if differs else ""
        html = f'<tr><td class="attr">{label}{tag}</td>'
        for i, cell in enumerate(cells):
            css = "best" if best == i and differs else ("diff" if differs else "")
            html += f'<td class="{css}">{cell}</td>'
        return html + "</tr>"

    prices = list(sel["avg_price"])
    ratings = list(sel["rating"])
    html = '<table class="compare"><tr><th>Feature</th>' + "".join(f"<th>{ui.esc(x)}</th>" for x in sel["name"]) + "</tr>"
    html += row("💰 Price (avg. for one)", [f"₹{p}" for p in prices], len(set(prices)) > 1, cheapest)
    html += row("⭐ Rating", [f"{r:.1f} / 5" for r in ratings], len(set(ratings)) > 1, best_rated)
    html += row("📍 Location", [ui.esc(x) for x in sel["location"]], sel["location"].nunique() > 1)
    html += row("🎨 Ambience", [ui.esc(x) for x in sel["ambience"]], sel["ambience"].nunique() > 1)
    html += row("🍽️ Food categories", [_list_cell(sorted(s), common_food) for s in food_sets],
                len({frozenset(s) for s in food_sets}) > 1)
    html += row("🔌 Facilities", [_list_cell(sorted(s), common_fac) for s in fac_sets],
                len({frozenset(s) for s in fac_sets}) > 1, most_fac)
    html += "</table>"
    st.markdown(html, unsafe_allow_html=True)
    st.caption("Green = best value in that row. Yellow chips = items that not every selected cafe offers.")

    st.markdown("#### Quick verdict")
    st.write(f"💰 **Cheapest:** {sel.loc[cheapest, 'name']} (₹{sel.loc[cheapest, 'avg_price']})  \n"
             f"⭐ **Highest rated:** {sel.loc[best_rated, 'name']} ({sel.loc[best_rated, 'rating']:.1f})  \n"
             f"🔌 **Most facilities:** {sel.loc[most_fac, 'name']} ({len(fac_sets[most_fac])})")

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(sel, x="name", y="avg_price", title="Average price (₹)", labels={"name": "", "avg_price": "₹"},
                     color_discrete_sequence=["#6F4E37"])
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig)
    with c2:
        fig = px.bar(sel, x="name", y="rating", title="Rating", range_y=[0, 5], labels={"name": "", "rating": "Rating"},
                     color_discrete_sequence=["#C99A4B"])
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig)
