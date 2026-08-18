"""
main.py

Entry point for the MovieFinder command-line application. Handles the
main menu loop and wires together the API client, favorites manager,
and CLI display utilities. Run with:

    python main.py
"""

import sys

import config
import utils
from api_client import ApiClientError, MovieNotFoundError, OmdbApiClient
from favorites import FavoritesManager


def handle_search(api_client: OmdbApiClient, favorites: FavoritesManager) -> None:
    """
    Handle the "Search Movies" menu option: prompt for a title, display
    results, let the user select one, show its details, and offer to
    add it to favorites.

    Args:
        api_client: The OMDb API client to use for searching.
        favorites: The FavoritesManager used to save selected movies.
    """
    title = utils.prompt_nonempty("\nEnter movie name: ")

    try:
        results = api_client.search_movies(title)
    except MovieNotFoundError as exc:
        print(f"\nNo movies found: {exc}")
        return
    except ApiClientError as exc:
        print(f"\nError contacting the movie database: {exc}")
        return

    if not results:
        print("\nNo movies found for that search.")
        return

    utils.print_search_results(results)

    valid_indexes = [str(i) for i in range(1, len(results) + 1)]
    choice = utils.prompt_choice(
        f"Select a movie (1-{len(results)}, or 0 to cancel): ",
        valid_choices=valid_indexes + ["0"],
    )

    if choice == "0":
        return

    selected = results[int(choice) - 1]

    try:
        full_movie = api_client.get_movie_details(selected.imdb_id)
    except MovieNotFoundError as exc:
        print(f"\nCould not load movie details: {exc}")
        return
    except ApiClientError as exc:
        print(f"\nError contacting the movie database: {exc}")
        return

    utils.print_movie_details(full_movie)

    sub_choice = utils.prompt_choice(
        "1. Add to Favorites\n2. Back\nChoose an option: ",
        valid_choices=["1", "2"],
    )

    if sub_choice == "1":
        added = favorites.add(full_movie)
        if added:
            print(f"\n'{full_movie.title}' was added to your favorites.")
        else:
            print(f"\n'{full_movie.title}' is already in your favorites.")


def handle_view_favorites(favorites: FavoritesManager) -> None:
    """
    Handle the "View Favorites" menu option.

    Args:
        favorites: The FavoritesManager to read favorites from.
    """
    utils.print_favorites_list(favorites.get_all())


def handle_search_favorites(favorites: FavoritesManager) -> None:
    """
    Handle the "Search Favorites" menu option.

    Args:
        favorites: The FavoritesManager to search within.
    """
    query = utils.prompt_nonempty("\nEnter a title to search within favorites: ")
    matches = favorites.search(query)

    if not matches:
        print("\nNo favorites matched your search.")
        return

    utils.print_favorites_list(matches)


def handle_remove_favorite(favorites: FavoritesManager) -> None:
    """
    Handle the "Remove Favorite" menu option.

    Args:
        favorites: The FavoritesManager to remove a movie from.
    """
    all_favorites = favorites.get_all()

    if not all_favorites:
        print("\nYou have no favorite movies to remove.")
        return

    utils.print_favorites_list(all_favorites)

    valid_indexes = [str(i) for i in range(1, len(all_favorites) + 1)]
    choice = utils.prompt_choice(
        f"Select a movie to remove (1-{len(all_favorites)}, or 0 to cancel): ",
        valid_choices=valid_indexes + ["0"],
    )

    if choice == "0":
        return

    selected = all_favorites[int(choice) - 1]
    favorites.remove(selected.imdb_id)
    print(f"\n'{selected.title}' was removed from your favorites.")


def handle_export_favorites(favorites: FavoritesManager) -> None:
    """
    Handle the "Export Favorites" menu option.

    Args:
        favorites: The FavoritesManager to export favorites from.
    """
    export_path = input(
        "\nEnter export file path (press Enter for 'favorites_export.json'): "
    ).strip()
    if not export_path:
        export_path = "favorites_export.json"

    count = favorites.export_to_json(export_path)
    print(f"\nExported {count} favorite movie(s) to '{export_path}'.")


def run() -> None:
    """Run the main MovieFinder CLI loop."""
    if not config.is_api_key_configured():
        print(
            "Warning: OMDB_API_KEY is not set. Movie searches will not work "
            "until you configure it (see .env.example / README.md).\n"
        )

    api_client = OmdbApiClient()
    favorites = FavoritesManager(config.FAVORITES_FILE_PATH)

    menu_actions = {
        "1": lambda: handle_search(api_client, favorites),
        "2": lambda: handle_view_favorites(favorites),
        "3": lambda: handle_search_favorites(favorites),
        "4": lambda: handle_remove_favorite(favorites),
        "5": lambda: handle_export_favorites(favorites),
    }

    while True:
        utils.print_main_menu()
        choice = utils.prompt_choice("Choose an option: ", valid_choices=list(menu_actions) + ["6"])

        if choice == "6":
            print("\nThanks for using MovieFinder. Goodbye!")
            break

        action = menu_actions[choice]
        action()
        print()


def main() -> None:
    """Program entry point with top-level error handling."""
    try:
        run()
    except KeyboardInterrupt:
        print("\n\nExiting MovieFinder. Goodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
