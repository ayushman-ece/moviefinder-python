"""
test_favorites.py

Unit tests for the FavoritesManager class in favorites.py, covering
saving, removing, searching, and JSON storage handling.
"""

import json
import os
import sys
import tempfile
import unittest

# Ensure the project root is on sys.path so 'favorites' and 'movie' can be
# imported when running tests directly (e.g. python -m unittest discover).
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from favorites import FavoritesManager
from movie import Movie


def make_movie(imdb_id="tt0816692", title="Interstellar", year="2014", genre="Sci-Fi"):
    """Helper to quickly build a Movie instance for tests."""
    return Movie(imdb_id=imdb_id, title=title, year=year, genre=genre)


class TestFavoritesManager(unittest.TestCase):
    """Tests for FavoritesManager: add, remove, search, and persistence."""

    def setUp(self):
        # Use a temporary directory so tests never touch real project data.
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_path = os.path.join(self.temp_dir.name, "favorites.json")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_starts_empty_when_file_does_not_exist(self):
        manager = FavoritesManager(self.storage_path)
        self.assertEqual(manager.get_all(), [])

    def test_add_movie_saves_to_favorites(self):
        manager = FavoritesManager(self.storage_path)
        movie = make_movie()
        added = manager.add(movie)

        self.assertTrue(added)
        self.assertEqual(len(manager.get_all()), 1)
        self.assertTrue(manager.is_favorite("tt0816692"))

    def test_add_duplicate_movie_is_rejected(self):
        manager = FavoritesManager(self.storage_path)
        movie = make_movie()
        manager.add(movie)
        added_again = manager.add(movie)

        self.assertFalse(added_again)
        self.assertEqual(len(manager.get_all()), 1)

    def test_add_persists_to_json_file(self):
        manager = FavoritesManager(self.storage_path)
        manager.add(make_movie())

        self.assertTrue(os.path.exists(self.storage_path))
        with open(self.storage_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["imdb_id"], "tt0816692")

    def test_favorites_reload_from_existing_file(self):
        manager = FavoritesManager(self.storage_path)
        manager.add(make_movie())

        reloaded_manager = FavoritesManager(self.storage_path)
        self.assertEqual(len(reloaded_manager.get_all()), 1)
        self.assertEqual(reloaded_manager.get_all()[0].title, "Interstellar")

    def test_corrupted_json_file_falls_back_to_empty_list(self):
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as file:
            file.write("not valid json{{{")

        manager = FavoritesManager(self.storage_path)
        self.assertEqual(manager.get_all(), [])

    def test_remove_existing_movie(self):
        manager = FavoritesManager(self.storage_path)
        manager.add(make_movie())

        removed = manager.remove("tt0816692")
        self.assertTrue(removed)
        self.assertEqual(manager.get_all(), [])

    def test_remove_nonexistent_movie_returns_false(self):
        manager = FavoritesManager(self.storage_path)
        removed = manager.remove("tt9999999")
        self.assertFalse(removed)

    def test_search_finds_partial_case_insensitive_matches(self):
        manager = FavoritesManager(self.storage_path)
        manager.add(make_movie(imdb_id="tt0816692", title="Interstellar"))
        manager.add(make_movie(imdb_id="tt0468569", title="The Dark Knight"))

        results = manager.search("inter")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "Interstellar")

    def test_search_with_empty_query_returns_empty_list(self):
        manager = FavoritesManager(self.storage_path)
        manager.add(make_movie())
        self.assertEqual(manager.search("   "), [])

    def test_export_to_json_writes_all_favorites(self):
        manager = FavoritesManager(self.storage_path)
        manager.add(make_movie(imdb_id="tt0816692", title="Interstellar"))
        manager.add(make_movie(imdb_id="tt0468569", title="The Dark Knight"))

        export_path = os.path.join(self.temp_dir.name, "exported.json")
        count = manager.export_to_json(export_path)

        self.assertEqual(count, 2)
        self.assertTrue(os.path.exists(export_path))
        with open(export_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        self.assertEqual(len(data), 2)


if __name__ == "__main__":
    unittest.main()
