"""
src/ui/input_page.py

Premium dark-mode ingredient input page (stage: "input").
Hardened: session-state guards, spinner labels, error boundaries, footer.
"""

from __future__ import annotations
import streamlit as st

from src.agents.recipe_agent import (
    SUPPORTED_CUISINES,
    detect_ingredients_from_image,
    get_recipes,
)
from src.tools.halal_filter import filter_haram, get_halal_substitutes
from src.tools.translator import get_language_options
from src.ui.components import inject_css

_CUISINE_EMOJIS: dict[str, str] = {
    "Any":                    "🌍",
    "Desi / Pakistani":       "🍛",
    "Chinese":                "🥢",
    "Italian":                "🍝",
    "Arabic / Middle Eastern":"🥙",
    "Turkish":                "🫕",
    "Mexican":                "🌮",
    "Thai":                   "🍜",
    "Continental":            "🥩",
    "Fast Food (Halal)":      "🍔",
}

_FOOTER = (
    '<div style="text-align:center;padding:40px 0 10px 0;">'
    '<span style="font-size:13px;color:#3A3D55;">'
    '🍽 Halal Chef AI — Powered by Hugging Face AI | All recipes are 100% Halal ✅'
    '</span></div>'
)


def _render_error(message: str, key_suffix: str = "") -> None:
    """Render a styled error card with a Try Again button."""
    st.markdown(
        f'<div style="background:rgba(231,76,60,0.08);border:1px solid rgba(231,76,60,0.35);'
        f'border-radius:12px;padding:20px 24px;margin:12px 0;">'
        f'<p style="color:#F87171;font-weight:700;margin:0 0 6px 0;">❌ Something went wrong</p>'
        f'<p style="color:#8890A8;font-size:14px;margin:0;">{message}</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    if st.button("🔄 Try Again", key=f"try_again_{key_suffix}"):
        st.rerun()


def input_page() -> None:
    inject_css()

    # ── Hero ───────────────────────────────────────────────────────────────────
    st.markdown(
        """
        <div class="hero">
            <span class="hero-emoji">🍽</span>
            <div class="hero-title">Halal Chef AI</div>
            <div class="hero-tagline">
                Tell us what's in your kitchen — we'll craft 3 delicious,<br>
                100&percnt; halal recipes crafted by AI just for you.
            </div>
            <div class="hero-chips">
                <span class="hero-chip">✅ Halal Verified</span>
                <span class="hero-chip">🤖 Hugging Face AI</span>
                <span class="hero-chip">📸 Ingredient Scanner</span>
                <span class="hero-chip">🌍 Multi-Language</span>
                <span class="hero-chip">📱 WhatsApp Share</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Image Upload ───────────────────────────────────────────────────────────
    st.markdown('<p class="section-label">📷 Scan Ingredients with Camera</p>', unsafe_allow_html=True)
    st.markdown(
        '<p style="color:#8890A8;font-size:13px;margin:-6px 0 10px 0;">'
        'Upload a photo of your ingredients — AI will detect them automatically.</p>',
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Upload ingredient photo",
        type=["jpg", "jpeg", "png"],
        key="ingredient_image_uploader",
        label_visibility="collapsed",
    )

    detected_from_image: list[str] = []
    if uploaded_file is not None:
        col_preview, col_results = st.columns([1, 2])
        with col_preview:
            st.image(uploaded_file, use_container_width=True, caption="Uploaded photo")
        with col_results:
            try:
                with st.spinner("🔍 Detecting ingredients from your photo..."):
                    image_bytes = uploaded_file.getvalue()
                    detected_from_image = detect_ingredients_from_image(image_bytes)

                if detected_from_image:
                    pills_html = "".join(
                        f'<span style="display:inline-block;background:rgba(0,200,150,0.15);'
                        f'color:#00C896;border:1px solid #00C896;border-radius:100px;'
                        f'padding:3px 12px;font-size:12px;font-weight:600;margin:3px;">'
                        f'{ing}</span>'
                        for ing in detected_from_image
                    )
                    st.markdown(
                        f'<div style="margin-top:8px;">'
                        f'<p style="color:#00C896;font-weight:700;font-size:13px;margin-bottom:8px;">'
                        f'✅ {len(detected_from_image)} ingredient(s) detected:</p>'
                        f'{pills_html}</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.warning("⚠️ No ingredients detected. Please type them below.")
            except Exception as exc:
                _render_error(
                    f"Could not scan the image: {exc}. Please type your ingredients manually.",
                    key_suffix="img_scan",
                )

    # ── Ingredient Input ───────────────────────────────────────────────────────
    st.markdown(
        '<p class="section-label" style="margin-top:20px;">🥘 Your Ingredients</p>',
        unsafe_allow_html=True,
    )
    prefill = ", ".join(detected_from_image) if detected_from_image else ""
    ingredient_input = st.text_input(
        "Ingredients",
        value=prefill,
        placeholder="e.g. chicken, onion, tomato, garlic, ginger, oil",
        label_visibility="collapsed",
        key="ingredient_text_input",
    )
    st.markdown(
        '<p style="color:#8890A8;font-size:12px;margin-top:-6px;">'
        'Separate with commas · At least 2 ingredients required</p>',
        unsafe_allow_html=True,
    )

    # ── Cuisine Grid (responsive: 5 wide / 2 narrow fallback via CSS) ─────────
    st.markdown('<hr class="section-sep"/>', unsafe_allow_html=True)
    st.markdown('<p class="section-label">🌏 Choose Cuisine Style</p>', unsafe_allow_html=True)

    selected_cuisine: str = st.session_state.get("cuisine", "Any")
    cuisines = SUPPORTED_CUISINES

    for row_start in range(0, len(cuisines), 5):
        row = cuisines[row_start: row_start + 5]
        # Use 5 cols; on narrow viewports Streamlit stacks them naturally
        cols = st.columns(len(row))
        for col, cuisine in zip(cols, row):
            with col:
                emoji  = _CUISINE_EMOJIS.get(cuisine, "🍽")
                is_sel = cuisine == selected_cuisine
                bg     = "rgba(0,200,150,0.15)" if is_sel else "#1E2130"
                border = "#00C896"               if is_sel else "#2A2D3E"
                lc     = "#00C896"               if is_sel else "#8890A8"
                st.markdown(
                    f'<div style="background:{bg};border:2px solid {border};'
                    f'border-radius:12px;padding:14px 6px;text-align:center;'
                    f'transition:all 0.2s;margin-bottom:4px;">'
                    f'<div style="font-size:28px;">{emoji}</div>'
                    f'<div style="font-size:11px;font-weight:600;color:{lc};'
                    f'margin-top:4px;line-height:1.3;">{cuisine}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                btn_label = "✓ Selected" if is_sel else "Select"
                if st.button(btn_label, key=f"cuisine_{cuisine}", use_container_width=True):
                    st.session_state.cuisine = cuisine
                    st.rerun()

    # ── Servings Stepper ───────────────────────────────────────────────────────
    st.markdown('<hr class="section-sep"/>', unsafe_allow_html=True)
    st.markdown('<p class="section-label">🍽 Number of Servings</p>', unsafe_allow_html=True)

    servings: int = max(1, int(st.session_state.get("servings", 2)))
    c_minus, c_num, c_plus = st.columns([1, 1, 1])
    with c_minus:
        if st.button("−", key="srv_minus", use_container_width=True):
            if servings > 1:
                st.session_state.servings = servings - 1
                st.rerun()
    with c_num:
        st.markdown(
            f'<div class="servings-num">{servings}</div>'
            f'<p style="text-align:center;color:#8890A8;font-size:12px;margin-top:2px;">'
            f'serving{"s" if servings != 1 else ""}</p>',
            unsafe_allow_html=True,
        )
    with c_plus:
        if st.button("+", key="srv_plus", use_container_width=True):
            if servings < 20:
                st.session_state.servings = servings + 1
                st.rerun()

    # ── Language ───────────────────────────────────────────────────────────────
    st.markdown('<hr class="section-sep"/>', unsafe_allow_html=True)
    st.markdown('<p class="section-label">🌐 Recipe Language</p>', unsafe_allow_html=True)
    lang_opts = get_language_options()
    current_lang = st.session_state.get("language", "English")
    if current_lang not in lang_opts:
        current_lang = "English"
    language = st.radio(
        "Language",
        options=lang_opts,
        index=lang_opts.index(current_lang),
        horizontal=True,
        label_visibility="collapsed",
        key="lang_radio_input",
    )
    st.session_state.language = language

    # ── Find Button ────────────────────────────────────────────────────────────
    st.markdown('<hr class="section-sep"/>', unsafe_allow_html=True)
    find_btn = st.button(
        "🔍  Find My Halal Recipes",
        key="find_btn",
        use_container_width=True,
        type="primary",
    )

    if find_btn:
        raw = [i.strip() for i in ingredient_input.split(",") if i.strip()]

        if len(raw) < 2:
            st.error("⚠️ Please enter at least **2 ingredients** to generate recipes.")
            return

        # Halal filter
        haram = filter_haram(raw)
        if haram:
            warning_md = "⚠️ **Haram ingredients detected.** Suggested substitutes:\n"
            for item in haram:
                sub = get_halal_substitutes(item)
                warning_md += f"\n• ❌ **{item}** → ✅ *{sub}*"
            st.warning(warning_md)
            st.info("Removing haram items and continuing with halal ingredients…")
            haram_set = {h.lower() for h in haram}
            raw = [i for i in raw if i.lower() not in haram_set]
            if len(raw) < 2:
                st.error("Not enough halal ingredients. Please update your list.")
                return

        st.session_state.ingredients = raw

        try:
            with st.spinner("👨‍🍳 Finding halal recipes for you..."):
                result = get_recipes(
                    raw,
                    st.session_state.get("cuisine", "Any"),
                    st.session_state.get("servings", 2),
                )
        except Exception as exc:
            _render_error(str(exc), key_suffix="get_recipes")
            return

        if "error" in result:
            _render_error(result["error"], key_suffix="recipe_err")
            return

        recipes = result.get("recipes", [])
        if not recipes:
            _render_error(
                "No recipes were returned. Please try different ingredients.",
                key_suffix="no_recipes",
            )
            return

        st.session_state.results = recipes
        st.session_state.error = None
        st.session_state.stage = "results"
        st.rerun()

    # ── Saved shortcut ─────────────────────────────────────────────────────────
    st.markdown("")
    if st.button("❤️ View Saved Recipes", key="saved_shortcut", use_container_width=False):
        st.session_state.stage = "saved"
        st.rerun()

    # ── Footer ─────────────────────────────────────────────────────────────────
    st.markdown(_FOOTER, unsafe_allow_html=True)
