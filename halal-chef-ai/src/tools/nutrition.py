"""
src/tools/nutrition.py

Estimates nutrition per serving using Hugging Face free Inference API.
Uses requests (already a dependency — no new packages needed).
"""

from __future__ import annotations
import json
import re
import requests

_HF_BASE_URL = "https://router.huggingface.co/v1/chat/completions"
_FREE_MODELS = [
    "Qwen/Qwen2.5-72B-Instruct",
    "mistralai/Mistral-7B-Instruct-v0.3",
    "HuggingFaceH4/zephyr-7b-beta",
]

_api_key = ""
try:
    from src.config.settings import HF_TOKEN
    _api_key = HF_TOKEN
except Exception:
    pass

_ZERO: dict = {
    "calories": 0,
    "protein_g": 0.0,
    "carbs_g": 0.0,
    "fat_g": 0.0,
    "fiber_g": 0.0,
}


def _coerce_number(value: object) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    try:
        cleaned = re.sub(r"[^\d.]", "", str(value))
        return float(cleaned) if cleaned else 0.0
    except (ValueError, TypeError):
        return 0.0


def _call_hf(prompt: str) -> str:
    if not _api_key:
        raise RuntimeError("No HF token")
    headers = {
        "Authorization": f"Bearer {_api_key}",
        "Content-Type": "application/json",
    }
    for model in _FREE_MODELS:
        try:
            resp = requests.post(
                _HF_BASE_URL,
                headers=headers,
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 512,
                },
                timeout=60,
            )
            data = resp.json()
            if "error" in data:
                continue
            content = data["choices"][0]["message"]["content"]
            if content:
                return content.strip()
        except Exception:
            continue
    raise RuntimeError("All HF models failed")


def estimate_nutrition(ingredients: list[str], servings: int) -> dict:
    if not ingredients or not _api_key:
        return dict(_ZERO)

    ingredient_list = "\n".join(f"- {i}" for i in ingredients)
    prompt = (
        f"Estimate the nutritional content per serving for a recipe with "
        f"{servings} serving(s) made from these ingredients:\n"
        f"{ingredient_list}\n\n"
        "Respond ONLY with a valid JSON object (no markdown, no explanation) "
        "using exactly these keys:\n"
        '{"calories": <integer>, "protein_g": <float>, "carbs_g": <float>, '
        '"fat_g": <float>, "fiber_g": <float>}\n'
        "All values must be plain numbers — no units, no text."
    )

    try:
        text = _call_hf(prompt)
        text = re.sub(r"^```[a-z]*\n?", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\n?```$", "", text)
        data = json.loads(text)
        return {
            "calories": int(_coerce_number(data.get("calories", 0))),
            "protein_g": _coerce_number(data.get("protein_g", 0.0)),
            "carbs_g":   _coerce_number(data.get("carbs_g", 0.0)),
            "fat_g":     _coerce_number(data.get("fat_g", 0.0)),
            "fiber_g":   _coerce_number(data.get("fiber_g", 0.0)),
        }
    except Exception:
        return dict(_ZERO)


def format_nutrition_display(nutrition_dict: dict) -> str:
    cal     = nutrition_dict.get("calories", 0)
    protein = nutrition_dict.get("protein_g", 0.0)
    carbs   = nutrition_dict.get("carbs_g", 0.0)
    fat     = nutrition_dict.get("fat_g", 0.0)
    fiber   = nutrition_dict.get("fiber_g", 0.0)

    rows_data = [
        ("🔥", "Calories",      f"{cal} kcal"),
        ("💪", "Protein",       f"{protein:.1f} g"),
        ("🍞", "Carbohydrates", f"{carbs:.1f} g"),
        ("🧈", "Fat",           f"{fat:.1f} g"),
        ("🌿", "Fiber",         f"{fiber:.1f} g"),
    ]
    rows_html = "".join(
        f'<div class="nutrition-row">'
        f'<span><span class="nutrition-icon">{icon}</span>'
        f'<span class="nutrition-key">{key}</span></span>'
        f'<span class="nutrition-val">{val}</span>'
        f'</div>'
        for icon, key, val in rows_data
    )
    return (
        f'<div class="nutrition-card">'
        f'<div class="nutrition-label">📊 Nutrition per serving</div>'
        f'{rows_html}'
        f'</div>'
    )
