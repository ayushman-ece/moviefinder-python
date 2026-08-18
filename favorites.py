"""
favorites.py

Manages the user's local list of favorite movies, including loading and
saving to a JSON file on disk, adding/removing movies, searching within
favorites, and exporting favorites to a JSON file.
"""

import json
import os
from typing import List

from movie import Movie


class FavoritesManager:
    """Handles persistence and operations for the user's favorite movies."""

    def __init__(self, storage_path: str) -> None:
        """
        Initialize the FavoritesManager.

        Args:
            storage_path: Path to the JSON file used to store favorites.
        """
        self.storage_path = storage_path
        self._movies: List[Movie] = []
        self._load()

    def _load(self) -> None:
        """
        Load favorites from the storage file into memory.

        If the file does not exist yet, starts with an empty list. If the
        file exists but is corrupted or unreadable, falls back to an
        empty list rather than crashing the application.
        """
        if not os.path.exists(self.storage_path):
            self._movies = []
            return

        try:
            with open(self.storage_path, "r", encoding="utf-8") as file:
                raw_data = json.load(file)
        except (json.JSONDecodeError, OSError):
            self._movies = []
            return

        if not isinstance(raw_data, list):
            self._movies = []
            return

        self._movies = [Movie.from_dict(item) for item in raw_data if isinstance(item, dict)]

    def _save(self) -> None:
        """
        Persist the current in-memory favorites list to the storage file.

        Creates the containing directory if it does not already exist.
        """
        directory = os.path.dirname(self.storage_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        with open(self.storage_path, "w", encoding="utf-8") as file:
            json.dump([movie.to_dict() for movie in self._movies], file, indent=2)

    def get_all(self) -> List[Movie]:
        """
        Get all favorite movies.

        Returns:
            list[Movie]: A copy of the list of favorite movies.
        """
        return list(self._movies)

    def is_favorite(self, imdb_id: str) -> bool:
        """
        Check whether a movie is already in the favorites list.

        Args:
            imdb_id: The IMDb ID to check for.

        Returns:
            bool: True if the movie is already a favorite.
        """
        return any(movie.imdb_id == imdb_id for movie in self._movies)

    def add(self, movie: Movie) -> bool:
        """
        Add a movie to favorites, if it isn't already present.

        Args:
            movie: The Movie object to add.

        Returns:
            bool: True if the movie was added, False if it was already
                a favorite (no duplicate is added).
        """
        if self.is_favorite(movie.imdb_id):
            return False

        self._movies.append(movie)
        self._save()
        return True

    def remove(self, imdb_id: str) -> bool:
        """
        Remove a movie from favorites by its IMDb ID.

        Args:
            imdb_id: The IMDb ID of the movie to remove.

        Returns:
            bool: True if a movie was removed, False if no matching
                movie was found.
        """
        original_count = len(self._movies)
        self._movies = [movie for movie in self._movies if movie.imdb_id != imdb_id]

        removed = len(self._movies) < original_count
        if removed:
            self._save()
        return removed

    def search(self, query: str) -> List[Movie]:
        """
        Search favorites by title (case-insensitive, partial match).

        Args:
            query: The search text to match against favorite titles.

        Returns:
            list[Movie]: Matching favorite movies. Returns an empty list
                if query is empty/whitespace.
        """
        query = (query or "").strip().lower()
        if not query:
            return []

        return [movie for movie in self._movies if query in movie.title.lower()]

    def export_to_json(self, export_path: str) -> int:
        """
        Export all favorites to a JSON file at the given path.

        Args:
            export_path: Destination file path for the exported JSON.

        Returns:
            int: The number of movies exported.
        """
        directory = os.path.dirname(export_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        with open(export_path, "w", encoding="utf-8") as file:
            json.dump([movie.to_dict() for movie in self._movies], file, indent=2)

        return len(self._movies)
