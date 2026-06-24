"""
src/ui/saved_page.py

Saved recipes page with ratings, cook-mode routing, removal, and export.
Uses global design system from components.py. Includes footer.
"""

from __future__ import annotations
import streamlit as st

from src.memory.session_store import (
    get_saved_recipes,
    get_rating,
    clear_saved_recipes,
    save_recipe as _store_save,
)
from src.ui.components import inject_css

_FOOTER = (
    '<div style="text-align:center;padding:40px 0 10px 0;">'
    '<span style="font-size:13px;color:#3A3D55;">'
    '🍽 Halal Chef AI — Powered by Hugging Face AI | All recipes are 100% Halal ✅'
    '</span></div>'
)


def _stars_display(stars: int) -> str:
    return "⭐" * max(0, min(stars, 5)) + "☆" * (5 - max(0, min(stars, 5)))


def _export_text(recipes: list[dict]) -> str:
    lines: list[str] = [
        "═══════════════════════════════════",
        "       ❤️  HALAL CHEF AI — SAVED RECIPES",
        "═══════════════════════════════════\n",
    ]
    for i, recipe in enumerate(recipes, start=1):
        name        = recipe.get("name", "Unnamed")
        desc        = recipe.get("description", "")
        ingredients = recipe.get("ingredients", [])
        steps       = recipe.get("steps", [])
        time_val    = recipe.get("time", "?")
        diff        = recipe.get("difficulty", "?")
        rating_data = get_rating(name) or {}
        stars       = rating_data.get("stars", 0)
        notes       = rating_data.get("notes", "")

        lines.append(f"── Recipe {i}: {name} ──")
        if desc:
            lines.append(f"   {desc}")
        lines.append(f"   ⏱ Time: {time_val} min   |   📊 Difficulty: {diff}")
        if stars:
            lines.append(f"   Rating: {_stars_display(stars)}")
        if notes:
            lines.append(f"   Notes: {notes}")
        lines.append("")
        lines.append("   Ingredients:")
        for ing in ingredients:
            lines.append(f"     • {ing}")
        lines.append("")
        lines.append("   Steps:")
        for n, step in enumerate(steps, 1):
            lines.append(f"     {n}. {step}")
        lines.append("")
        lines.append("   ✅ Halal Certified — No haram ingredients.")
        lines.append("─" * 50 + "\n")

    lines.append("Made with 🤖 Halal Chef AI")
    return "\n".join(lines)


def saved_page() -> None:
    inject_css()

    # ── Header ─────────────────────────────────────────────────────────────────
    col_title, col_back = st.columns([3, 1])
    with col_title:
        st.markdown(
            '<h2 style="color:#EAEDF5;font-weight:800;margin:0;">❤️ Your Saved Recipes</h2>',
            unsafe_allow_html=True,
        )
    with col_back:
        if st.button("⬅️ Back", key="saved_back_btn", use_container_width=True):
            st.session_state.stage = "input"
            st.rerun()

    # ── Session-state guard: load saved list ───────────────────────────────────
    try:
        saved: list[dict] = get_saved_recipes()
    except Exception:
        saved = []

    # ── Empty state ────────────────────────────────────────────────────────────
    if not saved:
        st.markdown(
            '<div style="text-align:center;padding:60px 20px;">'
            '<div style="font-size:56px;">🍽</div>'
            '<h3 style="color:#EAEDF5;margin:12px 0 6px;">No saved recipes yet</h3>'
            '<p style="color:#8890A8;">Generate recipes and tap ❤️ Save Recipe to collect your favourites here.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.button("🔍 Find Recipes", key="find_from_saved"):
            st.session_state.stage = "input"
            st.rerun()
        st.markdown(_FOOTER, unsafe_allow_html=True)
        return

    # ── Export button ──────────────────────────────────────────────────────────
    export_text = _export_text(saved)
    st.download_button(
        label="📥 Export All Recipes (.txt)",
        data=export_text,
        file_name="halal_chef_saved_recipes.txt",
        mime="text/plain",
        key="export_all_btn",
    )
    st.markdown('<hr class="section-sep"/>', unsafe_allow_html=True)

    # ── Recipe cards ───────────────────────────────────────────────────────────
    to_remove: list[int] = []

    for idx, recipe in enumerate(saved):
        try:
            name        = recipe.get("name", "Unnamed")
            diff        = recipe.get("difficulty", "?")
            time_val    = recipe.get("time", "?")
            description = recipe.get("description", "")
            ingredients = recipe.get("ingredients", [])
            rating_data = get_rating(name) or {}
            stars       = rating_data.get("stars", 0)
            notes       = rating_data.get("notes", "")

            # Card wrapper
            st.markdown(
                f'<div class="recipe-card card-accent-{(idx % 3) + 1}">'
                f'<div class="card-title">{name}</div>',
                unsafe_allow_html=True,
            )

            # Badges
            diff_cls = {"Easy": "badge-easy", "Medium": "badge-medium", "Hard": "badge-hard"}.get(diff, "badge-medium")
            st.markdown(
                f'<div class="badge-row">'
                f'<span class="badge badge-halal">✅ HALAL</span>'
                f'<span class="badge badge-time">⏱ {time_val} min</span>'
                f'<span class="badge {diff_cls}">📊 {diff}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

            if description:
                st.markdown(
                    f'<div class="card-desc" style="margin-top:6px;">{description}</div>',
                    unsafe_allow_html=True,
                )

            # Star rating
            if stars:
                st.markdown(
                    f'<div style="color:#FFD166;margin:8px 0;">'
                    f'{_stars_display(stars)}'
                    f'<span style="color:#8890A8;font-size:12px;margin-left:8px;">'
                    f'{stars}/5 stars'
                    f'{("  —  " + notes) if notes else ""}'
                    f'</span></div>',
                    unsafe_allow_html=True,
                )

            # Ingredient preview
            if ingredients:
                preview = ", ".join(ingredients[:5])
                if len(ingredients) > 5:
                    preview += f" +{len(ingredients) - 5} more"
                st.markdown(
                    f'<div style="color:#8890A8;font-size:13px;margin-top:4px;">🛒 {preview}</div>',
                    unsafe_allow_html=True,
                )

            st.markdown("</div>", unsafe_allow_html=True)

        except Exception as exc:
            st.error(f"Could not render saved recipe #{idx + 1}: {exc}")

        # Action buttons (outside the card div so Streamlit renders them)
        col_cook, col_remove = st.columns([1, 1])
        with col_cook:
            if st.button("🍳 Cook This", key=f"saved_cook_{idx}", use_container_width=True, type="primary"):
                st.session_state.selected_recipe = recipe
                st.session_state.cook_step = 0
                st.session_state.stage = "cook_mode"
                st.rerun()
        with col_remove:
            if st.button("🗑 Remove", key=f"saved_remove_{idx}", use_container_width=True):
                to_remove.append(idx)

        st.markdown("")

    # ── Apply removals ─────────────────────────────────────────────────────────
    if to_remove:
        try:
            updated = [r for i, r in enumerate(saved) if i not in to_remove]
            clear_saved_recipes()
            for r in updated:
                _store_save(r)
            st.session_state.saved_recipes = updated
        except Exception as exc:
            st.error(f"Could not remove recipe: {exc}")
        st.rerun()

    st.markdown(_FOOTER, unsafe_allow_html=True)
