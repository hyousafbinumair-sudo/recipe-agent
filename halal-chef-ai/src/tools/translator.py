"""
src/tools/translator.py

Translates a recipe dict into a target language using Hugging Face free Inference API.
Supported languages: English, Urdu, Arabic.
"""

from __future__ import annotations
import copy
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

_SUPPORTED_LANGUAGES = ["English", "Urdu", "Arabic"]


def get_language_options() -> list[str]:
    return list(_SUPPORTED_LANGUAGES)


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
                    "max_tokens": 1024,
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


def translate_recipe(recipe: dict, target_language: str) -> dict:
    """
    Translate recipe fields into target_language.
    Falls back to original recipe on any error.
    """
    if target_language == "English":
        return recipe
    if not _api_key:
        return recipe

    translated = copy.deepcopy(recipe)
    ingredients: list[str] = recipe.get("ingredients", [])
    steps: list[str] = recipe.get("steps", [])
    ingredients_block = "\n".join(f"- {i}" for i in ingredients)
    steps_block = "\n".join(f"{idx}. {s}" for idx, s in enumerate(steps, 1))

    prompt = f"""Translate the following recipe fields into {target_language}.
IMPORTANT rules:
- Keep all quantities and measurements (e.g. "2 cups", "500g", "1 tsp") in their original numeric format.
- Do NOT translate brand names or proper nouns.
- Return ONLY the translated content in the exact same structure below.
- Do not add any extra explanation.

[NAME]
{recipe.get("name", "")}

[DESCRIPTION]
{recipe.get("description", "")}

[INGREDIENTS]
{ingredients_block}

[STEPS]
{steps_block}
"""

    try:
        text = _call_hf(prompt)

        if "[NAME]" in text and "[DESCRIPTION]" in text:
            translated["name"] = text.split("[NAME]")[1].split("[DESCRIPTION]")[0].strip()

        if "[DESCRIPTION]" in text and "[INGREDIENTS]" in text:
            translated["description"] = text.split("[DESCRIPTION]")[1].split("[INGREDIENTS]")[0].strip()

        if "[INGREDIENTS]" in text and "[STEPS]" in text:
            ing_block = text.split("[INGREDIENTS]")[1].split("[STEPS]")[0].strip()
            translated_ings = [
                line.lstrip("- •").strip()
                for line in ing_block.splitlines()
                if line.strip()
            ]
            if translated_ings:
                translated["ingredients"] = translated_ings

        if "[STEPS]" in text:
            steps_out = text.split("[STEPS]")[1].strip()
            translated_steps = [
                re.sub(r"^\d+[\.)\]]\s*", "", line.strip())
                for line in steps_out.splitlines()
                if line.strip()
            ]
            if translated_steps:
                translated["steps"] = translated_steps

    except Exception:
        return recipe

    return translated
