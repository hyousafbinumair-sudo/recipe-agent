"""
src/memory/session_store.py

In-memory session storage for Halal Chef AI.
Provides functions to manage the active session and saved recipes/ratings.
"""

from typing import Any, Dict, List, Optional

# ── Internal store ─────────────────────────────────────────────────────────────
_session_data: Dict[str, Any] = {}
_saved_recipes: List[Dict[str, Any]] = []
_ratings: Dict[str, Dict[str, Any]] = {}  # keyed by recipe name


# ── Active session ─────────────────────────────────────────────────────────────

def save_session(data: Dict[str, Any]) -> None:
    """Overwrite the current session with *data*."""
    global _session_data
    _session_data = dict(data)


def get_session() -> Dict[str, Any]:
    """Return a copy of the current session data."""
    return dict(_session_data)


def clear_session() -> None:
    """Wipe the current session data."""
    global _session_data
    _session_data = {}


def has_session() -> bool:
    """Return True if there is any active session data, False otherwise."""
    return bool(_session_data)


# ── Saved recipes ──────────────────────────────────────────────────────────────

def save_recipe(recipe_dict: Dict[str, Any]) -> None:
    """Append *recipe_dict* to the saved recipes list."""
    _saved_recipes.append(dict(recipe_dict))


def get_saved_recipes() -> List[Dict[str, Any]]:
    """Return the list of saved recipe dictionaries."""
    return list(_saved_recipes)


def clear_saved_recipes() -> None:
    """Remove all saved recipes."""
    global _saved_recipes
    _saved_recipes = []


# ── Ratings ────────────────────────────────────────────────────────────────────

def save_rating(recipe_name: str, stars: int, notes: str = "") -> None:
    """Store a star rating and optional notes for *recipe_name*."""
    _ratings[recipe_name] = {"stars": stars, "notes": notes}


def get_rating(recipe_name: str) -> Optional[Dict[str, Any]]:
    """Return the rating dict for *recipe_name*, or None if not yet rated."""
    return _ratings.get(recipe_name)
