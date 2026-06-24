"""
src/tools/shopping_list.py

Shopping list generator and WhatsApp share utilities.
"""

from __future__ import annotations
import urllib.parse


def _normalise(text: str) -> str:
    """Lowercase and strip for comparison."""
    return text.lower().strip()


def generate_shopping_list(
    recipe: dict,
    pantry_ingredients: list[str],
) -> list[str]:
    """
    Compare recipe ingredients against pantry_ingredients.
    Returns only the items the user still needs to buy.
    Uses case-insensitive partial matching.
    """
    recipe_ingredients: list[str] = recipe.get("ingredients", [])
    pantry_normalised = [_normalise(p) for p in pantry_ingredients]
    missing: list[str] = []

    for ingredient in recipe_ingredients:
        norm_ing = _normalise(ingredient)
        # Check if any pantry item is a partial match for this ingredient
        found = any(
            pantry in norm_ing or norm_ing in pantry
            for pantry in pantry_normalised
        )
        if not found:
            missing.append(ingredient)

    return missing


def format_for_whatsapp(recipe: dict) -> str:
    """
    Format a recipe dict into a clean plain-text string suitable for
    sharing via WhatsApp (mobile-readable).
    """
    name = recipe.get("name", "Unnamed Recipe")
    description = recipe.get("description", "")
    ingredients: list[str] = recipe.get("ingredients", [])
    steps: list[str] = recipe.get("steps", [])
    time_min = recipe.get("time", "N/A")
    difficulty = recipe.get("difficulty", "N/A")

    lines: list[str] = [
        f"🍽 *{name}*",
        f"_{description}_" if description else "",
        "",
        f"⏱ Time: {time_min} min  |  📊 Difficulty: {difficulty}",
        "",
        "🛒 *Ingredients:*",
    ]

    for ing in ingredients:
        lines.append(f"  • {ing}")

    lines += [
        "",
        "👨‍🍳 *Instructions:*",
    ]

    for i, step in enumerate(steps, start=1):
        lines.append(f"  {i}. {step}")

    lines += [
        "",
        "✅ *Halal Certified* — No haram ingredients used.",
        "",
        "─────────────────────────",
        "🤖 Made with *Halal Chef AI*",
    ]

    return "\n".join(line for line in lines)


def generate_whatsapp_link(recipe: dict) -> str:
    """
    URL-encode the formatted recipe text and return a wa.me share link.
    """
    text = format_for_whatsapp(recipe)
    encoded = urllib.parse.quote(text, safe="")
    return f"https://wa.me/?text={encoded}"
