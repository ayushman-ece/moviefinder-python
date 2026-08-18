"""
movie.py

Defines the Movie class, a simple data model representing a single
movie's details. This keeps movie-related data logic separate from
both the API client and the favorites storage logic.
"""

from typing import Any, Dict


class Movie:
    """Represents a single movie and its details."""

    def __init__(
        self,
        imdb_id: str,
        title: str,
        year: str = "N/A",
        genre: str = "N/A",
        rating: str = "N/A",
        runtime: str = "N/A",
        plot: str = "N/A",
        poster: str = "N/A",
    ) -> None:
        """
        Initialize a Movie instance.

        Args:
            imdb_id: The unique IMDb identifier for the movie.
            title: The movie's title.
            year: The release year.
            genre: A comma-separated list of genres.
            rating: The IMDb rating (as a string, e.g. "8.7").
            runtime: The runtime, e.g. "169 min".
            plot: A short plot description.
            poster: A URL to the movie's poster image.
        """
        if not imdb_id:
            raise ValueError("Movie must have a non-empty imdb_id")
        if not title:
            raise ValueError("Movie must have a non-empty title")

        self.imdb_id = imdb_id
        self.title = title
        self.year = year or "N/A"
        self.genre = genre or "N/A"
        self.rating = rating or "N/A"
        self.runtime = runtime or "N/A"
        self.plot = plot or "N/A"
        self.poster = poster or "N/A"

    @classmethod
    def from_omdb_search_result(cls, data: Dict[str, Any]) -> "Movie":
        """
        Build a Movie instance from a single OMDb search-result entry.

        Search results from OMDb only contain basic fields (Title, Year,
        imdbID, Type, Poster) -- full details like genre, plot, and
        rating are fetched separately when a movie is selected.

        Args:
            data: A dictionary representing one entry from OMDb's "Search"
                results list.

        Returns:
            Movie: A Movie instance populated with the available fields.
        """
        return cls(
            imdb_id=data.get("imdbID", ""),
            title=data.get("Title", "Unknown Title"),
            year=data.get("Year", "N/A"),
            poster=data.get("Poster", "N/A"),
        )

    @classmethod
    def from_omdb_details(cls, data: Dict[str, Any]) -> "Movie":
        """
        Build a Movie instance from a full OMDb "details" response.

        Args:
            data: A dictionary representing the full movie details
                returned by OMDb when querying by imdbID.

        Returns:
            Movie: A Movie instance populated with full details.
        """
        return cls(
            imdb_id=data.get("imdbID", ""),
            title=data.get("Title", "Unknown Title"),
            year=data.get("Year", "N/A"),
            genre=data.get("Genre", "N/A"),
            rating=data.get("imdbRating", "N/A"),
            runtime=data.get("Runtime", "N/A"),
            plot=data.get("Plot", "N/A"),
            poster=data.get("Poster", "N/A"),
        )

    def to_dict(self) -> Dict[str, str]:
        """
        Convert the Movie instance into a plain dictionary, suitable for
        JSON serialization.

        Returns:
            dict: A dictionary representation of the movie.
        """
        return {
            "imdb_id": self.imdb_id,
            "title": self.title,
            "year": self.year,
            "genre": self.genre,
            "rating": self.rating,
            "runtime": self.runtime,
            "plot": self.plot,
            "poster": self.poster,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> "Movie":
        """
        Build a Movie instance from a plain dictionary (e.g. loaded from
        the local favorites JSON file).

        Args:
            data: A dictionary previously produced by to_dict().

        Returns:
            Movie: A reconstructed Movie instance.
        """
        return cls(
            imdb_id=data.get("imdb_id", ""),
            title=data.get("title", "Unknown Title"),
            year=data.get("year", "N/A"),
            genre=data.get("genre", "N/A"),
            rating=data.get("rating", "N/A"),
            runtime=data.get("runtime", "N/A"),
            plot=data.get("plot", "N/A"),
            poster=data.get("poster", "N/A"),
        )

    def summary_line(self) -> str:
        """
        Return a short one-line summary of the movie (title + year),
        used when displaying search results.

        Returns:
            str: A formatted summary string.
        """
        return f"{self.title} ({self.year})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Movie):
            return NotImplemented
        return self.imdb_id == other.imdb_id

    def __repr__(self) -> str:
        return f"Movie(imdb_id={self.imdb_id!r}, title={self.title!r}, year={self.year!r})"
