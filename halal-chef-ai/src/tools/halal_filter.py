"""
src/tools/halal_filter.py

Halal ingredient filter — detects haram ingredients and suggests substitutes.
"""

from __future__ import annotations

# ── Haram ingredient list ──────────────────────────────────────────────────────
HARAM_INGREDIENTS: list[str] = [
    "pork",
    "bacon",
    "ham",
    "lard",
    "gelatin (non-halal)",
    "gelatin",
    "alcohol",
    "wine",
    "beer",
    "rum",
    "whiskey",
    "vanilla extract (alcohol-based)",
    "vanilla extract",
    "pepperoni",
    "salami",
    "prosciutto",
]

# ── Substitute map ─────────────────────────────────────────────────────────────
_SUBSTITUTES: dict[str, str] = {
    "pork": "chicken or beef",
    "bacon": "beef strips or turkey bacon",
    "ham": "halal turkey or beef ham",
    "lard": "vegetable oil or ghee",
    "gelatin (non-halal)": "agar-agar or halal-certified gelatin",
    "gelatin": "agar-agar or halal-certified gelatin",
    "alcohol": "halal stock or fruit juice",
    "wine": "halal stock or grape juice",
    "beer": "sparkling water or halal ginger ale",
    "rum": "apple juice",
    "whiskey": "apple cider or halal vanilla essence",
    "vanilla extract (alcohol-based)": "halal vanilla essence or vanilla powder",
    "vanilla extract": "halal vanilla essence or vanilla powder",
    "pepperoni": "halal beef pepperoni",
    "salami": "halal beef salami",
    "prosciutto": "halal beef bresaola",
}


def _normalise(text: str) -> str:
    """Return lowercase, stripped version for comparison."""
    return text.lower().strip()


def is_halal(ingredients: list[str]) -> bool:
    """
    Return False if any ingredient contains a haram substance
    (case-insensitive, partial match).
    """
    return len(filter_haram(ingredients)) == 0


def filter_haram(ingredients: list[str]) -> list[str]:
    """
    Return the subset of *ingredients* that contain haram substances.
    Uses case-insensitive partial matching.
    """
    offenders: list[str] = []
    for ingredient in ingredients:
        norm_ingredient = _normalise(ingredient)
        for haram in HARAM_INGREDIENTS:
            norm_haram = _normalise(haram)
            if norm_haram in norm_ingredient or norm_ingredient in norm_haram:
                offenders.append(ingredient)
                break  # Only flag once per ingredient
    return offenders


def get_halal_substitutes(ingredient: str) -> str:
    """
    Return a suggested halal substitute for a given haram ingredient.
    Falls back to a generic message if no specific substitute is mapped.
    """
    norm = _normalise(ingredient)
    # Try exact match first
    if norm in _SUBSTITUTES:
        return _SUBSTITUTES[norm]
    # Partial match
    for key, substitute in _SUBSTITUTES.items():
        if key in norm or norm in key:
            return substitute
    return "a halal-certified alternative"
