"""
Automated tests. Run from the project folder with:   python -m unittest discover -s tests -v
A temporary database is used, so your real brewai.db is never touched.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
TMP_DB = Path(tempfile.mkdtemp()) / "test_brewai.db"
os.environ["BREWAI_DB"] = str(TMP_DB)     # must be set BEFORE importing database

import database                              # noqa: E402
from recommendation import recommend_cafes   # noqa: E402


class BrewaiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database.init_db()

    def test_seed_has_25_plus_cafes_and_no_double_seed(self):
        n = len(database.get_cafes_df())
        self.assertGreaterEqual(n, 25)
        database.init_db()
        self.assertEqual(len(database.get_cafes_df()), n)

    def test_scores_in_range_sorted_and_deterministic(self):
        df = database.get_cafes_df()
        prefs = {"location": "Jayanagar", "budget": (150, 350), "ambience": ["Peaceful"],
                 "purposes": ["Studying"], "foods": ["Coffee"], "facilities": ["Wi-Fi"], "keywords": "quiet"}
        a = recommend_cafes(df, prefs, 10)
        b = recommend_cafes(df, prefs, 10)
        self.assertTrue(((a["score"] >= 0) & (a["score"] <= 100)).all())
        self.assertEqual(list(a["score"]), sorted(a["score"], reverse=True))
        self.assertEqual(list(a["score"]), list(b["score"]))
        self.assertEqual(a.iloc[0]["location"], "Jayanagar")
        self.assertTrue(all(len(r) > 0 for r in a["reasons"]))

    def test_empty_preferences_and_empty_dataset(self):
        df = database.get_cafes_df()
        res = recommend_cafes(df, {}, 5)
        self.assertEqual(len(res), 5)
        self.assertTrue(res["rating"].is_monotonic_decreasing)
        self.assertTrue(recommend_cafes(df.iloc[0:0], {}, 5).empty)

    def test_new_cafe_is_used_by_engine_and_duplicates_blocked(self):
        data = {"name": "Zen Test Cafe", "location": "Hebbal", "avg_price": 275, "rating": 4.8,
                "ambience": "Peaceful", "food_categories": ["Desserts"], "facilities": ["Wi-Fi"],
                "purposes": ["Date"], "description": "A test cafe added during automated testing."}
        ok, _ = database.add_cafe(data)
        self.assertTrue(ok)
        ok2, _ = database.add_cafe({**data, "name": "zen test cafe", "location": "HEBBAL"})
        self.assertFalse(ok2)
        res = recommend_cafes(database.get_cafes_df(), {"location": "Hebbal", "ambience": ["Peaceful"]}, 3)
        self.assertEqual(res.iloc[0]["name"], "Zen Test Cafe")

    def test_favourites_persist_and_remove(self):
        cid = int(database.get_cafes_df().iloc[0]["id"])
        database.add_favourite(cid)
        database.add_favourite(cid)                       # duplicate click must not create two rows
        self.assertEqual(len(database.get_favourites_df()), 1)
        database.remove_favourite(cid)
        self.assertTrue(database.get_favourites_df().empty)


if __name__ == "__main__":
    unittest.main()
