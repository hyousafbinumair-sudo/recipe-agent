"""
src/agents/recipe_agent.py

Hugging Face Inference API-powered halal recipe agent.
Uses the HF Serverless Inference API (OpenAI-compatible endpoint).
FREE — no credit card required. Sign up at huggingface.co with any email.

All public functions catch every exception and never propagate to the UI.
"""

from __future__ import annotations
import re
import requests

_HF_BASE_URL = "https://router.huggingface.co/v1/chat/completions"

# Free models in priority order — tries each until one works
_FREE_MODELS = [
    "Qwen/Qwen2.5-72B-Instruct",
    "mistralai/Mistral-7B-Instruct-v0.3",
    "HuggingFaceH4/zephyr-7b-beta",
]

_init_error = ""
_api_key = ""
try:
    from src.config.settings import HF_TOKEN
    _api_key = HF_TOKEN
except Exception as _e:
    _init_error = f"{type(_e).__name__}: {str(_e)}"

# ── Supported cuisines ─────────────────────────────────────────────────────────
SUPPORTED_CUISINES: list[str] = [
    "Any",
    "Desi / Pakistani",
    "Chinese",
    "Italian",
    "Arabic / Middle Eastern",
    "Turkish",
    "Mexican",
    "Thai",
    "Continental",
    "Fast Food (Halal)",
]


# ── Internal helpers ───────────────────────────────────────────────────────────

def _call_hf(prompt: str) -> str:
    """
    Call Hugging Face Inference API (OpenAI-compatible).
    Tries models in order. Raises RuntimeError if all fail.
    """
    if not _api_key:
        raise RuntimeError(
            f"HF_TOKEN not set — check your .env file. "
            f"(Internal Error: {_init_error})"
        )

    headers = {
        "Authorization": f"Bearer {_api_key}",
        "Content-Type": "application/json",
    }

    last_error = ""
    for model in _FREE_MODELS:
        try:
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 2048,
                "temperature": 0.7,
            }
            response = requests.post(
                _HF_BASE_URL,
                headers=headers,
                json=payload,
                timeout=60,
            )
            data = response.json()

            if "error" in data:
                last_error = str(data["error"])
                continue  # try next model

            content = data["choices"][0]["message"]["content"]
            if content and content.strip():
                return content.strip()

        except requests.exceptions.Timeout:
            last_error = f"Request timed out for {model}"
            continue
        except Exception as exc:
            last_error = str(exc)
            continue

    raise RuntimeError(
        f"All Hugging Face models failed. Last error: {last_error}"
    )


def _generate(prompt: str) -> str:
    """Public wrapper around _call_hf for clarity."""
    return _call_hf(prompt)


def _parse_recipes(text: str) -> list[dict]:
    """
    Parse the structured text response into a list of recipe dicts.
    Expects markers: [RECIPE N], [NAME], [DESCRIPTION], [INGREDIENTS],
                     [STEPS], [TIME], [DIFFICULTY], [HALAL NOTE]
    """
    recipes: list[dict] = []

    recipe_blocks = re.split(r"\[RECIPE\s+\d+\]", text, flags=re.IGNORECASE)
    recipe_blocks = [b.strip() for b in recipe_blocks if b.strip()]

    for block in recipe_blocks:
        recipe: dict = {
            "name": "",
            "description": "",
            "ingredients": [],
            "steps": [],
            "time": "30",
            "difficulty": "Medium",
            "halal_note": "All ingredients are 100% halal certified.",
        }

        def _extract(marker_start: str, marker_end: str | None) -> str:
            pattern = (
                rf"\[{re.escape(marker_start)}\](.*?)\[{re.escape(marker_end)}\]"
                if marker_end
                else rf"\[{re.escape(marker_start)}\](.*?)$"
            )
            m = re.search(pattern, block, re.DOTALL | re.IGNORECASE)
            return m.group(1).strip() if m else ""

        recipe["name"] = (
            _extract("NAME", "DESCRIPTION") or _extract("NAME", "INGREDIENTS")
        )
        recipe["description"] = _extract("DESCRIPTION", "INGREDIENTS")

        raw_time = _extract("TIME", "DIFFICULTY") or "30"
        time_match = re.search(r"\d+", raw_time)
        recipe["time"] = time_match.group() if time_match else "30"

        recipe["difficulty"] = (
            _extract("DIFFICULTY", "HALAL NOTE")
            or _extract("DIFFICULTY", None)
            or "Medium"
        ).strip()

        ing_text = _extract("INGREDIENTS", "STEPS")
        if ing_text:
            recipe["ingredients"] = [
                re.sub(r"^[-•*]\s*", "", line).strip()
                for line in ing_text.splitlines()
                if line.strip() and not line.strip().startswith("[")
            ]

        steps_text = _extract("STEPS", "TIME") or _extract("STEPS", "HALAL NOTE")
        if steps_text:
            recipe["steps"] = [
                re.sub(r"^\d+[\.)\]]\s*", "", line).strip()
                for line in steps_text.splitlines()
                if line.strip() and not line.strip().startswith("[")
            ]

        halal_note = _extract("HALAL NOTE", None)
        if halal_note:
            recipe["halal_note"] = halal_note

        if recipe["name"] and (recipe["ingredients"] or recipe["steps"]):
            recipes.append(recipe)

    return recipes


def build_prompt(ingredients: list[str], cuisine: str, servings: int) -> str:
    ingredient_list = ", ".join(ingredients)
    cuisine_note = (
        f"Cuisine style: {cuisine}."
        if cuisine != "Any"
        else "Any cuisine style is acceptable."
    )
    return f"""You are a professional halal chef. Generate exactly 3 halal recipes.

CRITICAL: All recipes must be 100% halal. No pork, alcohol, lard, non-halal gelatin, or any haram ingredient.

Available ingredients: {ingredient_list}
{cuisine_note}
Number of servings: {servings}

You may suggest additional common pantry ingredients (salt, oil, water, spices) as needed.

Respond using EXACTLY this structure. Do not add extra text outside the markers:

[RECIPE 1]
[NAME]
Recipe name here
[DESCRIPTION]
A short 1-2 sentence description.
[INGREDIENTS]
- Ingredient 1 with quantity
- Ingredient 2 with quantity
[STEPS]
1. First step
2. Second step
[TIME]
35
[DIFFICULTY]
Easy
[HALAL NOTE]
Brief halal note.

[RECIPE 2]
[NAME]
...
[DESCRIPTION]
...
[INGREDIENTS]
...
[STEPS]
...
[TIME]
...
[DIFFICULTY]
...
[HALAL NOTE]
...

[RECIPE 3]
[NAME]
...
[DESCRIPTION]
...
[INGREDIENTS]
...
[STEPS]
...
[TIME]
...
[DIFFICULTY]
...
[HALAL NOTE]
...

Be creative and make all 3 recipes use the provided ingredients as the main base.
"""


def get_recipes(ingredients: list[str], cuisine: str, servings: int) -> dict:
    """
    Call HF Inference API, parse the response, return recipe dicts.
    Returns {"error": "..."} on any failure — never raises.
    """
    try:
        prompt = build_prompt(ingredients, cuisine, servings)
        text = _generate(prompt)
        recipes = _parse_recipes(text)
        if not recipes:
            return {
                "error": (
                    "AI returned an unexpected format. "
                    "Please try again with slightly different ingredients."
                )
            }
        return {"recipes": recipes[:3]}
    except RuntimeError as exc:
        return {"error": str(exc)}
    except Exception as exc:
        return {"error": f"Recipe generation failed: {exc}"}


def get_recipe_variation(recipe: dict, variation_type: str) -> dict:
    """
    Ask HF API for a *variation_type* variant of *recipe*.
    Returns original recipe on any failure.
    """
    name = recipe.get("name", "this recipe")
    ingredients = "\n".join(f"- {i}" for i in recipe.get("ingredients", []))
    steps = "\n".join(f"{i+1}. {s}" for i, s in enumerate(recipe.get("steps", [])))

    prompt = f"""You are a professional halal chef. Create a {variation_type} variation of the recipe below.

Original recipe: {name}
Ingredients:
{ingredients}

Steps:
{steps}

CRITICAL: The variation must remain 100% halal.
Respond using EXACTLY this structure:

[RECIPE 1]
[NAME]
{variation_type} {name}
[DESCRIPTION]
Brief description of how this variation differs.
[INGREDIENTS]
- Ingredient with quantity
[STEPS]
1. Step instruction
[TIME]
35
[DIFFICULTY]
Medium
[HALAL NOTE]
Halal certification note.
"""

    try:
        text = _generate(prompt)
        recipes = _parse_recipes(text)
        if recipes:
            return recipes[0]
    except Exception:
        pass

    return recipe  # Safe fallback


def detect_ingredients_from_image(image_bytes: bytes) -> list[str]:
    """
    Image detection is not supported on the free HF text-only models.
    Returns [] so the UI falls back to manual ingredient entry.
    """
    return []
