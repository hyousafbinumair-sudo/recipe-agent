"""
src/ui/results_page.py

Premium dark-mode recipe results page (stage: "results").
Hardened: session-state guards, spinner labels, error boundaries,
          image fallback divs, footer.
"""

from __future__ import annotations
import streamlit as st

from src.agents.recipe_agent import get_recipe_variation
from src.memory.session_store import (
    get_saved_recipes,
    save_rating,
    get_rating,
    save_recipe,
)
from src.tools.image_fetcher import (
    fetch_recipe_image,
    fetch_step_image,
    render_image_or_placeholder,
)
from src.tools.nutrition import estimate_nutrition, format_nutrition_display
from src.tools.shopping_list import generate_shopping_list, generate_whatsapp_link
from src.tools.translator import get_language_options, translate_recipe
from src.ui.components import (
    inject_css,
    render_badge,
    render_ingredient_tags,
    render_step,
    render_nutrition_card,
    render_recipe_header,
)

_VARIATION_TYPES = ["Spicier", "Healthier", "Quicker", "Budget-friendly"]

_FOOTER = (
    '<div style="text-align:center;padding:40px 0 10px 0;">'
    '<span style="font-size:13px;color:#3A3D55;">'
    '🍽 Halal Chef AI — Powered by Hugging Face AI | All recipes are 100% Halal ✅'
    '</span></div>'
)


def _error_card(message: str, key: str) -> None:
    st.markdown(
        f'<div style="background:rgba(231,76,60,0.08);border:1px solid rgba(231,76,60,0.35);'
        f'border-radius:12px;padding:16px 20px;margin:8px 0;">'
        f'<p style="color:#F87171;font-weight:700;margin:0 0 4px 0;">❌ Error</p>'
        f'<p style="color:#8890A8;font-size:13px;margin:0;">{message}</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    if st.button("🔄 Try Again", key=f"retry_{key}"):
        st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# Stars
# ─────────────────────────────────────────────────────────────────────────────

def _render_stars(recipe_name: str, card_idx: int) -> None:
    rating_data   = get_rating(recipe_name) or {}
    current_stars = rating_data.get("stars", 0)
    current_notes = rating_data.get("notes", "")

    st.markdown(
        '<p style="font-weight:700;color:#C8CEDE;font-size:14px;margin-bottom:6px;">'
        '⭐ Rate this recipe</p>',
        unsafe_allow_html=True,
    )
    star_cols = st.columns(5)
    for i, col in enumerate(star_cols, start=1):
        cls   = "star-filled" if i <= current_stars else "star-empty"
        glyph = "★"           if i <= current_stars else "☆"
        with col:
            st.markdown(
                f'<div style="text-align:center;font-size:22px;" class="{cls}">{glyph}</div>',
                unsafe_allow_html=True,
            )
            if st.button(str(i), key=f"star_{card_idx}_{i}", use_container_width=True):
                save_rating(recipe_name, i, current_notes)
                st.session_state[f"rating_stars_{card_idx}"] = i
                st.rerun()

    notes = st.text_area(
        "Notes",
        value=current_notes,
        key=f"notes_{card_idx}",
        placeholder="e.g. Added extra chilli — amazing!",
        label_visibility="collapsed",
        height=68,
    )
    if notes != current_notes:
        save_rating(recipe_name, current_stars, notes)


# ─────────────────────────────────────────────────────────────────────────────
# Single Recipe Card
# ─────────────────────────────────────────────────────────────────────────────

def _render_recipe_card(recipe: dict, idx: int, cuisine: str, servings: int) -> None:
    card_num = idx + 1

    # Open card wrapper + header badges
    st.markdown(render_recipe_header(recipe, card_num), unsafe_allow_html=True)
    st.markdown(
        render_badge(f"🌍 {cuisine}", "badge-cuisine") + "</div>",
        unsafe_allow_html=True,
    )

    # ── Recipe image ───────────────────────────────────────────────────────────
    try:
        with st.spinner("🖼 Loading recipe images..."):
            img_url = fetch_recipe_image(recipe.get("name", "halal food"))
        st.markdown(
            render_image_or_placeholder(
                img_url,
                alt=recipe.get("name", ""),
                style="width:100%;border-radius:14px;object-fit:cover;"
                      "max-height:300px;display:block;margin-bottom:16px;",
            ),
            unsafe_allow_html=True,
        )
    except Exception:
        st.markdown(
            render_image_or_placeholder(None, placeholder_label="food"),
            unsafe_allow_html=True,
        )

    # ── Ingredients ────────────────────────────────────────────────────────────
    with st.expander("🛒 Ingredients", expanded=False):
        st.markdown(
            render_ingredient_tags(recipe.get("ingredients", [])),
            unsafe_allow_html=True,
        )

    # ── Nutrition ──────────────────────────────────────────────────────────────
    with st.expander("📊 Nutrition Estimate", expanded=False):
        nut_key = f"nutrition_{idx}"
        if nut_key not in st.session_state:
            try:
                with st.spinner("📊 Calculating nutrition info..."):
                    st.session_state[nut_key] = estimate_nutrition(
                        recipe.get("ingredients", []), servings
                    )
            except Exception:
                st.session_state[nut_key] = {
                    "calories": 0, "protein_g": 0.0,
                    "carbs_g": 0.0, "fat_g": 0.0, "fiber_g": 0.0,
                }
        st.markdown(render_nutrition_card(st.session_state[nut_key]), unsafe_allow_html=True)

    # ── Steps with images ──────────────────────────────────────────────────────
    with st.expander("👨‍🍳 Step-by-Step Instructions", expanded=True):
        steps = recipe.get("steps", [])
        if not steps:
            st.markdown(
                '<p style="color:#8890A8;font-size:13px;">No steps available.</p>',
                unsafe_allow_html=True,
            )
        for s_num, step in enumerate(steps, start=1):
            col_img, col_txt = st.columns([1, 4])
            with col_img:
                try:
                    step_img_url = fetch_step_image(step)
                    if step_img_url:
                        st.image(step_img_url, use_container_width=True)
                    else:
                        st.markdown(
                            '<div style="background:#1E2130;border-radius:8px;'
                            'height:60px;display:flex;align-items:center;'
                            'justify-content:center;font-size:24px;">🥘</div>',
                            unsafe_allow_html=True,
                        )
                except Exception:
                    st.markdown(
                        '<div style="background:#1E2130;border-radius:8px;'
                        'height:60px;display:flex;align-items:center;'
                        'justify-content:center;font-size:24px;">🥘</div>',
                        unsafe_allow_html=True,
                    )
            with col_txt:
                st.markdown(render_step(s_num, step), unsafe_allow_html=True)

    # ── Rating ─────────────────────────────────────────────────────────────────
    st.markdown('<hr class="section-sep"/>', unsafe_allow_html=True)
    _render_stars(recipe.get("name", ""), idx)
    st.markdown('<hr class="section-sep"/>', unsafe_allow_html=True)

    # ── Action buttons row 1 ───────────────────────────────────────────────────
    b1, b2, b3 = st.columns(3)
    name = recipe.get("name", "Unnamed")

    with b1:
        if st.button("🍳 Start Cooking", key=f"cook_{idx}", use_container_width=True, type="primary"):
            st.session_state.selected_recipe = recipe
            st.session_state.cook_step = 0
            st.session_state.stage = "cook_mode"
            st.rerun()

    with b2:
        if st.button("❤️ Save Recipe", key=f"save_{idx}", use_container_width=True):
            try:
                existing = {r.get("name") for r in get_saved_recipes()}
                if name not in existing:
                    save_recipe(recipe)
                    st.session_state.saved_recipes = get_saved_recipes()
                    st.success(f"✅ '{name}' saved!")
                else:
                    st.info("Already in your saved list.")
            except Exception as exc:
                st.error(f"Could not save: {exc}")

    with b3:
        if st.button("📋 Copy Recipe", key=f"copy_{idx}", use_container_width=True):
            recipe_text = (
                f"{name}\n\n"
                + recipe.get("description", "") + "\n\n"
                + "Ingredients:\n"
                + "\n".join(f"  • {i}" for i in recipe.get("ingredients", []))
                + "\n\nSteps:\n"
                + "\n".join(f"  {n+1}. {s}" for n, s in enumerate(recipe.get("steps", [])))
            )
            st.code(recipe_text, language=None)

    # ── Action buttons row 2 ───────────────────────────────────────────────────
    b4, b5, b6 = st.columns(3)

    with b4:
        var_key = f"show_var_{idx}"
        if st.button("🔁 Get Variation", key=f"var_btn_{idx}", use_container_width=True):
            st.session_state[var_key] = not st.session_state.get(var_key, False)

        if st.session_state.get(var_key, False):
            var_type = st.selectbox(
                "Variation",
                _VARIATION_TYPES,
                key=f"var_sel_{idx}",
                label_visibility="collapsed",
            )
            if st.button("✨ Generate", key=f"var_go_{idx}", use_container_width=True):
                try:
                    with st.spinner(f"🔁 Creating {var_type} variation..."):
                        new_r = get_recipe_variation(recipe, var_type)
                    results = list(st.session_state.get("results", []))
                    if idx < len(results):
                        results[idx] = new_r
                        st.session_state.results = results
                    st.session_state[var_key] = False
                    st.rerun()
                except Exception as exc:
                    st.error(f"Variation failed: {exc}")

    with b5:
        shop_key = f"show_shop_{idx}"
        if st.button("🛒 Shopping List", key=f"shop_{idx}", use_container_width=True):
            st.session_state[shop_key] = not st.session_state.get(shop_key, False)

        if st.session_state.get(shop_key, False):
            try:
                pantry  = st.session_state.get("ingredients", [])
                missing = generate_shopping_list(recipe, pantry)
                if missing:
                    st.markdown(
                        '<p style="font-weight:700;color:#C8CEDE;font-size:13px;">'
                        'Items to buy:</p>',
                        unsafe_allow_html=True,
                    )
                    items_html = "".join(
                        f'<div style="padding:4px 0;color:#8890A8;font-size:13px;">• {item}</div>'
                        for item in missing
                    )
                    st.markdown(items_html, unsafe_allow_html=True)
                else:
                    st.success("🎉 You already have everything!")
            except Exception as exc:
                st.error(f"Shopping list error: {exc}")

    with b6:
        try:
            wa_link = generate_whatsapp_link(recipe)
            st.markdown(
                f'<a class="whatsapp-btn" href="{wa_link}" target="_blank" rel="noopener">'
                f'📱 Share on WhatsApp</a>',
                unsafe_allow_html=True,
            )
        except Exception:
            st.caption("WhatsApp share unavailable")

    # Close card wrapper
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("")


# ─────────────────────────────────────────────────────────────────────────────
# Page entry point
# ─────────────────────────────────────────────────────────────────────────────

def results_page() -> None:
    inject_css()

    # ── Session state guard ────────────────────────────────────────────────────
    recipes: list[dict] = st.session_state.get("results", [])
    if not isinstance(recipes, list):
        recipes = []

    cuisine: str = st.session_state.get("cuisine", "Any") or "Any"
    servings: int = max(1, int(st.session_state.get("servings", 2) or 2))

    # ── Top bar ────────────────────────────────────────────────────────────────
    top_l, top_r = st.columns([3, 1])
    with top_l:
        st.markdown(
            f'<h2 style="color:#EAEDF5;font-weight:800;margin:0;">'
            f'✨ {len(recipes)} Halal Recipe{"s" if len(recipes) != 1 else ""} Found</h2>'
            f'<p style="color:#8890A8;font-size:14px;margin:4px 0 0 0;">'
            f'Cuisine: <span style="color:#00C896;">{cuisine}</span> · '
            f'Servings: <span style="color:#00C896;">{servings}</span></p>',
            unsafe_allow_html=True,
        )
    with top_r:
        if st.button("🔄 Search Again", key="search_again", use_container_width=True):
            st.session_state.stage = "input"
            st.rerun()

    # ── Language selector ──────────────────────────────────────────────────────
    st.markdown('<hr class="section-sep"/>', unsafe_allow_html=True)
    lang_opts    = get_language_options()
    current_lang = st.session_state.get("language", "English")
    if current_lang not in lang_opts:
        current_lang = "English"

    sel_lang = st.radio(
        "🌐 Translate to:",
        lang_opts,
        index=lang_opts.index(current_lang),
        horizontal=True,
        key="results_lang",
    )

    if sel_lang != current_lang:
        st.session_state.language = sel_lang
        try:
            with st.spinner(f"🌍 Translating recipe..."):
                st.session_state.results = [
                    translate_recipe(r, sel_lang) for r in recipes
                ]
            for i in range(len(recipes)):
                st.session_state.pop(f"nutrition_{i}", None)
        except Exception as exc:
            st.error(f"Translation failed: {exc}")
        st.rerun()

    st.markdown('<hr class="section-sep"/>', unsafe_allow_html=True)

    # ── Empty state ────────────────────────────────────────────────────────────
    if not recipes:
        st.markdown(
            '<div style="text-align:center;padding:60px 0;">'
            '<div style="font-size:48px;">🍽</div>'
            '<h3 style="color:#EAEDF5;">No recipes found</h3>'
            '<p style="color:#8890A8;">Please go back and try different ingredients.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.button("⬅️ Back to Input", key="back_empty"):
            st.session_state.stage = "input"
            st.rerun()
        return

    # ── Recipe cards ───────────────────────────────────────────────────────────
    for i, recipe in enumerate(recipes):
        try:
            _render_recipe_card(recipe, i, cuisine, servings)
        except Exception as exc:
            st.error(f"Could not render recipe card {i + 1}: {exc}")

    # ── Footer ─────────────────────────────────────────────────────────────────
    st.markdown(_FOOTER, unsafe_allow_html=True)
