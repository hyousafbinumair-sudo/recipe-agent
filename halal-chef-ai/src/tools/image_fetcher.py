"""
src/tools/image_fetcher.py

Fetches food/recipe images from the Unsplash API.
Results are cached for 1 hour so repeated calls don't hammer the API.
Falls back to a styled emoji placeholder when key is missing or request fails.
"""

from __future__ import annotations
import streamlit as st
import requests

try:
    from src.config.settings import UNSPLASH_ACCESS_KEY
except Exception:
    UNSPLASH_ACCESS_KEY = ""

_UNSPLASH_ENDPOINT = "https://api.unsplash.com/search/photos"

# Guaranteed-to-exist Unsplash food photo used as hard fallback
_FALLBACK_URL = (
    "https://images.unsplash.com/photo-1504674900247-0877df9cc836"
    "?w=800&auto=format&fit=crop"
)


def _emoji_placeholder(label: str = "food") -> str:
    """
    Return an HTML div that acts as a styled image placeholder.
    Used when no image URL is available at all.
    """
    _emojis = {
        "food": "🍽",
        "cook": "👨‍🍳",
        "step": "🥘",
    }
    emoji = _emojis.get(label, "🍽")
    return (
        f'<div style="width:100%;min-height:200px;background:#1E2130;'
        f'border-radius:12px;display:flex;flex-direction:column;'
        f'align-items:center;justify-content:center;border:1px solid #2A2D3E;'
        f'margin-bottom:16px;">'
        f'<span style="font-size:56px;">{emoji}</span>'
        f'<span style="color:#8890A8;font-size:13px;margin-top:8px;">Image unavailable</span>'
        f'</div>'
    )


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_recipe_image(query: str) -> str | None:
    """
    Search Unsplash for *query* and return the URL of the first landscape result.
    Returns None if the key is missing so callers can render a placeholder div.
    Returns _FALLBACK_URL if the key is present but the request fails.
    Never raises.
    """
    if not UNSPLASH_ACCESS_KEY:
        return None  # Callers should render emoji placeholder

    try:
        response = requests.get(
            _UNSPLASH_ENDPOINT,
            params={
                "query": query,
                "per_page": 1,
                "orientation": "landscape",
            },
            headers={"Authorization": f"Client-ID {UNSPLASH_ACCESS_KEY}"},
            timeout=7,
        )
        response.raise_for_status()
        data = response.json()
        results = data.get("results", [])
        if results:
            return results[0]["urls"]["regular"]
    except Exception:
        pass

    return _FALLBACK_URL


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_step_image(step_description: str) -> str | None:
    """
    Extract the key cooking action from *step_description* (first 4 words),
    query Unsplash, and return the image URL (or None for placeholder).
    Falls back gracefully.
    """
    try:
        words = step_description.strip().split()
        query = " ".join(words[:4]) if words else "cooking food"
        return fetch_recipe_image(query)
    except Exception:
        return None


def render_image_or_placeholder(
    url: str | None,
    *,
    alt: str = "",
    style: str = "width:100%;border-radius:14px;object-fit:cover;max-height:300px;display:block;margin-bottom:16px;",
    placeholder_label: str = "food",
) -> str:
    """
    Return an HTML string: either an <img> tag if *url* is truthy,
    or a styled emoji placeholder div if *url* is None/empty.
    """
    if url:
        return f'<img src="{url}" alt="{alt}" style="{style}" />'
    return _emoji_placeholder(placeholder_label)
