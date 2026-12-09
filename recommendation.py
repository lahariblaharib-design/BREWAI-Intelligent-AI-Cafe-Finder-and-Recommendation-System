"""
recommendation.py
-----------------
The AI part of BREWAI: a CONTENT-BASED recommendation engine.

IDEA IN ONE PARAGRAPH
  We describe every cafe with features (ambience, purposes, food, description) and
  describe the user's wishes with the same kind of features. A cafe is recommended
  when its features are SIMILAR to what the user asked for.

HOW THE FINAL SCORE (0-100) IS CALCULATED
  1. TEXT SIMILARITY  (TF-IDF + Cosine Similarity)         weight 40
       ambience + purpose + food + free-text keywords  vs  cafe text
  2. BUDGET MATCH     (is the price inside the range?)     weight 20
  3. LOCATION MATCH   (same area?)                         weight 15
  4. FACILITIES MATCH (how many wanted facilities exist?)  weight 15
  5. RATING           (rating / 5)                         weight 10

  Every component is first converted to a number between 0 and 1.
  Final score = 100 * (sum of weight*component) / (sum of weights that are ACTIVE).

HANDLING MISSING PREFERENCES
  If the user leaves something empty (e.g. no location), that component is switched off
  and its weight is removed from the total, so the remaining parts are re-scaled to
  still give a fair 0-100 score. Rating is always active.
  NOTHING is random: the same input always gives the same scores.
"""
import re

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from database import to_list

WEIGHTS = {"text": 40, "budget": 20, "location": 15, "facilities": 15, "rating": 10}


# ------------------------------------------------------------------ text helpers
def _token(prefix, item):
    """'Friends Meetup' -> 'purpose_friends_meetup'. One word = one TF-IDF feature."""
    return prefix + "_" + re.sub(r"[^a-z0-9]+", "_", item.lower()).strip("_")


def build_cafe_text(row):
    """Turn one cafe into a 'document' of words that TF-IDF can read."""
    tokens = [_token("amb", row["ambience"])]
    tokens += [_token("purpose", p) for p in to_list(row["purposes"])]
    tokens += [_token("food", f) for f in to_list(row["food_categories"])]
    return " ".join(tokens) + " " + str(row["description"]).lower()


def build_user_text(ambience, purposes, foods, keywords):
    """Turn the user's choices into a 'document' written in the SAME vocabulary."""
    tokens = [_token("amb", a) for a in ambience]
    tokens += [_token("purpose", p) for p in purposes]
    tokens += [_token("food", f) for f in foods]
    return (" ".join(tokens) + " " + keywords.lower()).strip()


# ------------------------------------------------------------------ small scorers
def budget_score(price, low, high):
    """1.0 inside [low, high]; drops linearly to 0 as the price moves away from the range."""
    if low <= price <= high:
        return 1.0
    distance = (low - price) if price < low else (price - high)
    tolerance = max(high - low, 100)          # how far outside still gets partial credit
    return max(0.0, 1.0 - distance / tolerance)


def facility_score(cafe_facilities, wanted):
    """Fraction of the wanted facilities that the cafe offers (e.g. 2 of 3 = 0.67)."""
    if not wanted:
        return 0.0
    return len(set(to_list(cafe_facilities)) & set(wanted)) / len(wanted)


# ------------------------------------------------------------------ main function
def recommend_cafes(cafes_df, prefs, top_n=10):
    """
    cafes_df : DataFrame from database.get_cafes_df()
    prefs    : dict with keys location, budget (low, high) or None, ambience[], purposes[],
               foods[], facilities[], keywords (str)
    Returns a DataFrame sorted by 'score' (0-100) with 'reasons' and per-component points.
    """
    if cafes_df is None or cafes_df.empty:
        return pd.DataFrame()

    df = cafes_df.copy().reset_index(drop=True)

    # ---- read and clean the preferences (missing values become empty) ----
    location = prefs.get("location")
    location = None if location in (None, "", "Any") else str(location)
    budget = prefs.get("budget")
    ambience = list(prefs.get("ambience") or [])
    purposes = list(prefs.get("purposes") or [])
    foods = list(prefs.get("foods") or [])
    facilities = list(prefs.get("facilities") or [])
    keywords = (prefs.get("keywords") or "").strip()

    # ---- Component 1: TF-IDF + cosine similarity ----
    user_text = build_user_text(ambience, purposes, foods, keywords)
    has_text = bool(user_text)
    sims = np.zeros(len(df))
    if has_text:
        cafe_docs = [build_cafe_text(row) for _, row in df.iterrows()]
        # TF-IDF: gives rare, informative words a higher number than common words.
        vectorizer = TfidfVectorizer(sublinear_tf=True)
        cafe_matrix = vectorizer.fit_transform(cafe_docs)   # one vector per cafe
        user_vector = vectorizer.transform([user_text])     # one vector for the user
        # Cosine similarity: the angle between two vectors (1 = same direction, 0 = nothing shared).
        sims = cosine_similarity(user_vector, cafe_matrix).ravel()
    # Scale so that the most similar cafe gets 1.0 (keeps the 0-1 range fair for all prefs).
    best = sims.max() if len(sims) else 0
    text_comp = sims / best if best > 0 else np.zeros(len(df))

    # ---- Components 2-5 ----
    comps = {"text": text_comp}
    if budget:
        low, high = budget
        comps["budget"] = df["avg_price"].apply(lambda p: budget_score(p, low, high)).to_numpy()
    if location:
        comps["location"] = (df["location"].str.lower() == location.lower()).astype(float).to_numpy()
    if facilities:
        comps["facilities"] = df["facilities"].apply(lambda f: facility_score(f, facilities)).to_numpy()
    comps["rating"] = (df["rating"].clip(0, 5) / 5).to_numpy()

    # ---- Decide which components are ACTIVE and combine them ----
    active = {k: WEIGHTS[k] for k in comps if k != "text" or has_text}
    total_weight = sum(active.values())
    for key, weight in active.items():
        df["pts_" + key] = comps[key] * weight / total_weight * 100
    df["score"] = sum(df["pts_" + k] for k in active).round(1)
    for key in WEIGHTS:                         # keep columns for switched-off parts too
        if "pts_" + key not in df:
            df["pts_" + key] = 0.0
    df["pts_text"] = df["pts_text"].round(1)

    # ---- Build a human-readable reason for every cafe ----
    reasons = []
    for i, row in df.iterrows():
        why = []
        if location and row["location"].lower() == location.lower():
            why.append(f"Located in your preferred area, {row['location']}")
        if budget:
            if budget[0] <= row["avg_price"] <= budget[1]:
                why.append(f"Average price Rs.{row['avg_price']} fits your budget")
            else:
                why.append(f"Price Rs.{row['avg_price']} is slightly outside your budget")
        if row["ambience"] in ambience:
            why.append(f"{row['ambience']} ambience matches your choice")
        common = [p for p in to_list(row["purposes"]) if p in purposes]
        if common:
            why.append("Suitable for " + ", ".join(common))
        common = [f for f in to_list(row["food_categories"]) if f in foods]
        if common:
            why.append("Serves " + ", ".join(common))
        if facilities:
            have = [f for f in facilities if f in to_list(row["facilities"])]
            missing = [f for f in facilities if f not in have]
            if have:
                why.append("Has " + ", ".join(have))
            if missing:
                why.append("Missing " + ", ".join(missing))
        if has_text and sims[i] > 0:
            why.append(f"TF-IDF cosine similarity with your preferences: {sims[i] * 100:.0f}%")
        if row["rating"] >= 4.3:
            why.append(f"Highly rated ({row['rating']:.1f}/5)")
        reasons.append(why or ["Ranked on rating only because no other preferences were given"])
    df["reasons"] = reasons

    # Rank: best score first; ties broken by rating, then by lower price.
    df = df.sort_values(["score", "rating", "avg_price"], ascending=[False, False, True])
    return df.head(top_n).reset_index(drop=True)
