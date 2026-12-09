"""
database.py
-----------
All SQLite work lives here, so the rest of the app never writes SQL.

Tables
  cafes       - one row per cafe (demo cafes + cafes added by the user)
  favourites  - one row per saved cafe (linked to cafes.id)

The database file (brewai.db) is created automatically on first run.
"""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

import pandas as pd

from sample_data import DEMO_CAFES

# The environment variable lets the automated tests use a temporary database.
DB_PATH = Path(os.environ.get("BREWAI_DB", Path(__file__).resolve().parent / "brewai.db"))

CAFE_COLUMNS = ["id", "name", "location", "avg_price", "rating", "ambience",
                "food_categories", "facilities", "purposes", "description", "is_demo"]


@contextmanager
def db():
    """Open a connection, commit on success, roll back on error, always close."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")   # needed so favourites follow cafes
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def to_list(text):
    """Turn 'Coffee, Tea' into ['Coffee', 'Tea']. Safe for None / NaN / empty values."""
    if text is None or (isinstance(text, float) and pd.isna(text)):
        return []
    return [item.strip() for item in str(text).split(",") if item.strip()]


def init_db():
    """Create tables if they do not exist and insert demo cafes ONLY when the table is empty."""
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cafes (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                name            TEXT    NOT NULL,
                location        TEXT    NOT NULL,
                avg_price       INTEGER NOT NULL CHECK (avg_price > 0),
                rating          REAL    NOT NULL CHECK (rating >= 0 AND rating <= 5),
                ambience        TEXT    NOT NULL,
                food_categories TEXT    NOT NULL,
                facilities      TEXT    DEFAULT '',
                purposes        TEXT    DEFAULT '',
                description     TEXT    NOT NULL,
                is_demo         INTEGER NOT NULL DEFAULT 0,
                created_at      TEXT    DEFAULT CURRENT_TIMESTAMP
            )""")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS favourites (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                cafe_id  INTEGER NOT NULL UNIQUE,
                added_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (cafe_id) REFERENCES cafes(id) ON DELETE CASCADE
            )""")
        # Same name + same location (ignoring upper/lower case) = duplicate.
        conn.execute("""CREATE UNIQUE INDEX IF NOT EXISTS idx_cafe_unique
                        ON cafes (lower(name), lower(location))""")

        count = conn.execute("SELECT COUNT(*) FROM cafes").fetchone()[0]
        if count == 0:   # seed only when necessary
            conn.executemany(
                """INSERT OR IGNORE INTO cafes
                   (name, location, avg_price, rating, ambience, food_categories,
                    facilities, purposes, description, is_demo)
                   VALUES (:name, :location, :avg_price, :rating, :ambience,
                           :food_categories, :facilities, :purposes, :description, :is_demo)""",
                DEMO_CAFES)


def get_cafes_df():
    """Return ALL cafes as a pandas DataFrame (empty DataFrame with columns if none)."""
    with db() as conn:
        rows = conn.execute(f"SELECT {', '.join(CAFE_COLUMNS)} FROM cafes ORDER BY name").fetchall()
    df = pd.DataFrame([dict(r) for r in rows], columns=CAFE_COLUMNS)
    if not df.empty:
        df["avg_price"] = pd.to_numeric(df["avg_price"], errors="coerce").fillna(0).astype(int)
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0.0)
    return df


def add_cafe(data):
    """Insert a new cafe. Returns (True, message) or (False, error message)."""
    try:
        with db() as conn:
            conn.execute(
                """INSERT INTO cafes (name, location, avg_price, rating, ambience,
                                      food_categories, facilities, purposes, description, is_demo)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)""",
                (data["name"], data["location"], int(data["avg_price"]), float(data["rating"]),
                 data["ambience"], ", ".join(data["food_categories"]),
                 ", ".join(data["facilities"]), ", ".join(data["purposes"]), data["description"]))
        return True, f"'{data['name']}' was saved successfully."
    except sqlite3.IntegrityError:
        return False, "A cafe with this name already exists in this location."
    except (sqlite3.Error, KeyError, ValueError) as err:
        return False, f"Could not save the cafe: {err}"


# ---------------------------- favourites ----------------------------
def get_favourite_ids():
    with db() as conn:
        return {r["cafe_id"] for r in conn.execute("SELECT cafe_id FROM favourites")}


def add_favourite(cafe_id):
    with db() as conn:
        conn.execute("INSERT OR IGNORE INTO favourites (cafe_id) VALUES (?)", (int(cafe_id),))


def remove_favourite(cafe_id):
    with db() as conn:
        conn.execute("DELETE FROM favourites WHERE cafe_id = ?", (int(cafe_id),))


def get_favourites_df():
    """Saved cafes (full cafe details), newest favourite first."""
    cols = ", ".join(f"c.{c}" for c in CAFE_COLUMNS)
    with db() as conn:
        rows = conn.execute(f"""SELECT {cols} FROM favourites f
                                JOIN cafes c ON c.id = f.cafe_id
                                ORDER BY f.added_at DESC, f.id DESC""").fetchall()
    return pd.DataFrame([dict(r) for r in rows], columns=CAFE_COLUMNS)
