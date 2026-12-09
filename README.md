# 1. BREWAI – Intelligent AI Cafe Finder and Recommendation System

> **Demo-data notice:** all sample cafes are **fictional** and created only for this academic project. Their names, ratings,
> prices and locations are **not verified**, are **not real businesses** and are **not fetched from Google Maps** or any live
> source. The project works fully offline.

## 2. Abstract
BREWAI is a Python web application that helps users discover cafes that suit their needs. The user enters an area, budget,
ambience, purpose of visit, food choices and required facilities. A content-based machine-learning engine (TF-IDF +
cosine similarity + preference scoring) compares these preferences with every cafe and returns a ranked list with a
0–100 matching score and the reasons behind each recommendation. The system also provides cafe listings with filters,
cafe comparison, favourites, an "add cafe" form and an analytics dashboard. Data is stored in SQLite.

## 3. Introduction
Choosing a cafe is a common daily decision for students, professionals and families. Different visits need different
things: a student needs Wi-Fi and silence, a group of friends needs a lively setting, a family needs parking. BREWAI automates this
decision using simple, explainable machine learning.

## 4. Problem statement
Existing map and review applications show long lists sorted mostly by distance or rating. Users must read many reviews and
manually filter for budget, ambience and facilities. There is a need for a lightweight system that understands the user's
overall preferences and ranks cafes accordingly, while explaining *why* a cafe was recommended.

## 5. Objectives
1. Build a cafe recommendation system using TF-IDF and cosine similarity.
2. Combine text similarity with budget, location, facilities and rating into one normalised score (0–100).
3. Provide listings, filters, comparison and favourites.
4. Allow new cafes to be added and used by the AI instantly.
5. Visualise cafe data with an analytics dashboard.
6. Use only free, offline technologies.

## 6. Existing system
Typical cafe-search applications rely on keyword search, distance and star ratings. They need internet access, often depend
on paid or key-based APIs, and do not explain their ranking.

## 7. Proposed system
BREWAI is an offline, free, content-based recommender. It converts cafe descriptions and user preferences to numeric
vectors, measures similarity, adds rule-based scores (budget, location, facilities, rating) and shows human-readable reasons.

## 8. Technologies used
| Technology | Purpose |
|---|---|
| Python 3 | Main language |
| Streamlit | Web interface |
| Pandas | Data handling |
| Scikit-learn | TfidfVectorizer + cosine_similarity |
| SQLite (`sqlite3`) | Database (built into Python) |
| Plotly | Charts |

## 9. System requirements
* Windows 11 (also works on Linux/macOS), Python 3.9 or newer (3.10–3.12 recommended), VS Code
* 4 GB RAM, ~500 MB free disk space, no internet needed after installation

## 10. System architecture
```
User ──► Streamlit UI (app.py + modules/*)
              │  preferences                 ┌──────────────────────┐
              ▼                              │ SQLite: brewai.db     │
     recommendation.py  ◄── cafes DataFrame ◄┤  cafes | favourites   │
   (TF-IDF → cosine → scoring)               └──────────▲───────────┘
              │ ranked cafes + reasons                   │ database.py (all SQL)
              ▼                                          │ sample_data.py seeds demo cafes once
        Cards / charts shown to the user
```
Three layers: **Presentation** (`app.py`, `modules/`), **Logic** (`recommendation.py`), **Data** (`database.py`, `sample_data.py`).

## 11. Module descriptions
| Module | File | What it does |
|---|---|---|
| Home | `modules/home.py` | Welcome text, summary cards, navigation buttons, top-rated cafes |
| Smart Cafe Finder | `modules/search.py` | Preference form + results with match score and reasons |
| AI Recommendation Engine | `recommendation.py` | TF-IDF, cosine similarity, weighted scoring |
| Cafe Listings | `modules/listings.py` | Cards with filters (location, budget, ambience, rating) and sorting |
| Compare Cafes | `modules/compare.py` | Side-by-side table of 2–3 cafes, differences highlighted, charts |
| Favourites | `modules/favourites.py` | Saved cafes, removable, stored in SQLite |
| Add a Cafe | `modules/add_cafe.py` | Validated form; saves to SQLite; duplicates blocked |
| Analytics Dashboard | `modules/dashboard.py` | KPIs + Plotly charts |
| Shared UI | `modules/ui.py` | CSS loader, cards, favourite button |

## 12. AI algorithm explanation
### 12.1 TF-IDF in simple words
Computers cannot compare sentences, only numbers. **TF-IDF** converts text into numbers.
* **TF (Term Frequency):** how often a word appears in one cafe's text. A word that appears often describes that cafe well.
* **IDF (Inverse Document Frequency):** how *rare* the word is across all cafes. A word found in every cafe (e.g. "coffee") says little; a rare word (e.g. "rooftop") is more informative, so it gets a higher weight.
* **TF-IDF = TF × IDF.** Each cafe becomes a vector (a list of numbers, one per word).

Example: ambience `Peaceful` is stored as the token `amb_peaceful`. If only 6 of 28 cafes have it, it gets a decent weight.

### 12.2 Cosine similarity in simple words
Once the user's preferences and each cafe are vectors, we measure the **angle** between them.

`cos(θ) = (A · B) / (|A| × |B|)`

* 1 → same direction (very similar), 0 → nothing in common. It ignores text length, so long and short descriptions are compared fairly.

### 12.3 Complete scoring pipeline
| Component | Weight | Value (0 to 1) |
|---|---|---|
| Text similarity (ambience + purpose + food + keywords) | 40 | cosine similarity ÷ best similarity among all cafes |
| Budget | 20 | 1 if inside range, falls linearly to 0 as price moves outside |
| Location | 15 | 1 if same area, else 0 |
| Facilities | 15 | matched facilities ÷ requested facilities |
| Rating | 10 | rating ÷ 5 |

`Final score = 100 × Σ(weight × value) ÷ Σ(weights of ACTIVE components)`

**Missing preferences:** if the user leaves a field empty, its component is switched off and removed from the total, so
scores stay between 0 and 100. If nothing is chosen, cafes are ranked by rating only. **No random numbers are used** –
identical input always gives identical output.

## 13. Database design
**cafes**
| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | auto increment |
| name, location | TEXT | unique together (case-insensitive index) |
| avg_price | INTEGER | > 0 |
| rating | REAL | 0–5 |
| ambience | TEXT | one value |
| food_categories, facilities, purposes | TEXT | comma-separated lists |
| description | TEXT | used by TF-IDF |
| is_demo | INTEGER | 1 = demo data, 0 = added by user |
| created_at | TEXT | timestamp |

**favourites**: `id` (PK), `cafe_id` (UNIQUE, FOREIGN KEY → cafes.id, ON DELETE CASCADE), `added_at`.

The database file `brewai.db` is created automatically at first start; demo cafes are inserted only when the table is empty.

## 14. Installation instructions
1. Install Python from python.org (tick **Add Python to PATH**) and VS Code.
2. Open the `BREWAI` folder in VS Code (File → Open Folder) and open a terminal (Ctrl + `).
3. If PowerShell blocks activation, run once: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
4. Run:
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## 15. How to run the project
```
streamlit run app.py
```
The browser opens at http://localhost:8501. Stop the app with `Ctrl + C`.
To run the automated tests: `python -m unittest discover -s tests -v`

## 16. Expected output
* Home page with a brown hero banner, four summary cards (28 cafes, average rating, 7 locations, average price).
* Finder page returning ranked cafe cards with a match percentage, progress bar and bullet-point reasons.
* Listings, comparison table with highlighted differences, favourites page, add-cafe form with success/error messages, and a dashboard with bar and donut charts.

## 17. Advantages
Free and offline; explainable results; beginner-friendly modular code; real ML (not random); persistent storage; new cafes are instantly recommendable.

## 18. Limitations
* Data is small, fictional demo data – not live or verified.
* Content-based only: it does not learn from other users' behaviour.
* Location is matched by area name, not by GPS distance.
* No user accounts: favourites are shared by everyone using the same database file.

## 19. Future enhancements
Real map and distance integration, user login with personalised history, collaborative filtering, review sentiment analysis, cafe images upload, mobile app, cloud database.

## 20. Conclusion
BREWAI demonstrates how a simple, transparent machine-learning technique (TF-IDF + cosine similarity) combined with
rule-based scoring can solve a real-life recommendation problem. The modular design makes it easy to understand, test and extend.
