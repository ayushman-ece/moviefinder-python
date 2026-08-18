"""
test_movie.py

Unit tests for the Movie class in movie.py.
"""

import os
import sys
import unittest

# Ensure the project root is on sys.path so 'movie' can be imported
# when running tests directly (e.g. python -m unittest discover).
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from movie import Movie


class TestMovieCreation(unittest.TestCase):
    """Tests for creating Movie objects directly and from external data."""

    def test_create_movie_with_required_fields(self):
        movie = Movie(imdb_id="tt0816692", title="Interstellar")
        self.assertEqual(movie.imdb_id, "tt0816692")
        self.assertEqual(movie.title, "Interstellar")
        self.assertEqual(movie.year, "N/A")

    def test_create_movie_with_all_fields(self):
        movie = Movie(
            imdb_id="tt0816692",
            title="Interstellar",
            year="2014",
            genre="Adventure, Drama, Sci-Fi",
            rating="8.7",
            runtime="169 min",
            plot="A team of explorers...",
            poster="http://example.com/poster.jpg",
        )
        self.assertEqual(movie.year, "2014")
        self.assertEqual(movie.genre, "Adventure, Drama, Sci-Fi")
        self.assertEqual(movie.rating, "8.7")

    def test_missing_imdb_id_raises_error(self):
        with self.assertRaises(ValueError):
            Movie(imdb_id="", title="Interstellar")

    def test_missing_title_raises_error(self):
        with self.assertRaises(ValueError):
            Movie(imdb_id="tt0816692", title="")

    def test_from_omdb_search_result(self):
        raw = {
            "Title": "Interstellar",
            "Year": "2014",
            "imdbID": "tt0816692",
            "Type": "movie",
            "Poster": "http://example.com/poster.jpg",
        }
        movie = Movie.from_omdb_search_result(raw)
        self.assertEqual(movie.title, "Interstellar")
        self.assertEqual(movie.imdb_id, "tt0816692")

    def test_from_omdb_details(self):
        raw = {
            "Title": "Interstellar",
            "Year": "2014",
            "imdbID": "tt0816692",
            "Genre": "Adventure, Drama, Sci-Fi",
            "imdbRating": "8.7",
            "Runtime": "169 min",
            "Plot": "A team of explorers...",
        }
        movie = Movie.from_omdb_details(raw)
        self.assertEqual(movie.rating, "8.7")
        self.assertEqual(movie.runtime, "169 min")

    def test_to_dict_and_from_dict_roundtrip(self):
        movie = Movie(
            imdb_id="tt0816692",
            title="Interstellar",
            year="2014",
            genre="Sci-Fi",
            rating="8.7",
            runtime="169 min",
            plot="Plot text",
        )
        data = movie.to_dict()
        rebuilt = Movie.from_dict(data)
        self.assertEqual(movie, rebuilt)
        self.assertEqual(movie.title, rebuilt.title)

    def test_summary_line(self):
        movie = Movie(imdb_id="tt0816692", title="Interstellar", year="2014")
        self.assertEqual(movie.summary_line(), "Interstellar (2014)")

    def test_equality_based_on_imdb_id(self):
        movie_a = Movie(imdb_id="tt0816692", title="Interstellar")
        movie_b = Movie(imdb_id="tt0816692", title="Different Title")
        movie_c = Movie(imdb_id="tt9999999", title="Interstellar")
        self.assertEqual(movie_a, movie_b)
        self.assertNotEqual(movie_a, movie_c)


if __name__ == "__main__":
    unittest.main()
