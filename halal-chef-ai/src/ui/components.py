"""
src/ui/components.py

Global CSS injection and reusable HTML helper functions for Halal Chef AI.
"""

from __future__ import annotations
import streamlit as st


def inject_css() -> None:
    """Inject CSS to fix Material Icon rendering overlaps and bust browser cache."""
    st.markdown(
        """
        <style>
        /* ── Cache Bust & Icon Fix ───────────────────────────────────────── */
        /* Streamlit uses text-based Material Symbols (like "upload" or "arrow_right") 
           inside spans. If a previous cached CSS forced 'Inter' on spans, it breaks them.
           We explicitly force the correct Material Symbols font for those spans. */
           
        @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,400,0,0&display=swap');
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        /* Force Material Symbols on Streamlit's internal icon spans */
        span.material-symbols-rounded,
        span[class*="st-emotion-cache"]:not(.stMarkdown span):not(.badge):not(.ingredient-tag) {
            font-family: 'Material Symbols Rounded', 'Material Icons', system-ui !important;
            /* Prevent text overlap */
            letter-spacing: normal !important;
            word-wrap: normal !important;
            white-space: nowrap !important;
            direction: ltr !important;
        }

        /* Prevent button text overlaps */
        .stButton > button {
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 8px !important;
        }

        /* Expander headers */
        [data-testid="stExpander"] summary {
            display: flex !important;
            align-items: center !important;
        }
        
        /* ── Basic Dark Mode for App ─────────────────────────────────────── */
        .stApp {
            background: linear-gradient(135deg, #0F1117 0%, #1A1D2E 100%);
        }

        /* ── Custom Component Styles ─────────────────────────────────────── */
        .hero {
            background: linear-gradient(135deg, #00C896 0%, #7B2FBE 100%);
            border-radius: 20px; padding: 60px 40px; text-align: center;
            margin-bottom: 30px;
        }
        .hero-title { font-family: 'Inter', sans-serif; color: #fff; font-size: 48px; font-weight: 800; margin: 10px 0 8px; }
        .hero-tagline { font-family: 'Inter', sans-serif; color: rgba(255,255,255,0.85); font-size: 18px; margin: 0; }
        .recipe-card { background: rgba(30,33,48,0.92); border: 1px solid rgba(255,255,255,0.07); border-radius: 18px; padding: 26px; margin-bottom: 28px; }
        .card-accent-1 { border-top: 3px solid #00C896; }
        .card-accent-2 { border-top: 3px solid #7B2FBE; }
        .card-accent-3 { border-top: 3px solid #FF6B6B; }
        .card-title { font-family: 'Inter', sans-serif; font-size: 24px; font-weight: 800; color: #EAEDF5; margin: 6px 0; }
        .badge { font-family: 'Inter', sans-serif; display: inline-block; padding: 4px 12px; border-radius: 100px; font-size: 12px; font-weight: 700; margin: 2px 3px 2px 0; }
        .badge-halal { background: #00C896; color: #000; }
        .badge-easy { background: #2ECC71; color: #000; }
        .badge-medium { background: #F39C12; color: #000; }
        .badge-hard { background: #E74C3C; color: #fff; }
        .badge-cuisine { background: #7B2FBE; color: #fff; }
        .badge-time { background: transparent; color: #00C896; border: 1px solid #00C896; }
        .badge-row { display: flex; flex-wrap: wrap; gap: 4px; margin: 10px 0 14px 0; }
        .ingredient-tag { font-family: 'Inter', sans-serif; display: inline-block; background: #1E2130; color: #C8CEDE; border: 1px solid #00C896; border-radius: 100px; padding: 4px 13px; font-size: 12px; font-weight: 500; margin: 3px; }
        .ingredients-wrap { padding: 8px 0; }
        .step-row { display: flex; align-items: flex-start; gap: 12px; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.05); }
        .step-num { font-family: 'Inter', sans-serif; display: inline-flex; align-items: center; justify-content: center; min-width: 28px; height: 28px; border-radius: 50%; background: #00C896; color: #000; font-weight: 700; font-size: 13px; flex-shrink: 0; }
        .step-text { font-family: 'Inter', sans-serif; font-size: 14px; color: #C8CEDE; padding-top: 3px; }
        .nutrition-card { background: #161822; border-radius: 12px; padding: 18px; border: 1px solid #2A2D3E; margin: 10px 0; }
        .section-sep { border: none; border-top: 1px solid rgba(255,255,255,0.07); margin: 20px 0; }
        .whatsapp-btn { font-family: 'Inter', sans-serif; display: inline-block; background: #25D366; color: #fff !important; font-weight: 700; border-radius: 10px; padding: 9px 18px; text-decoration: none !important; font-size: 13px; }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────────────────────────
# HTML Helper Functions
# ─────────────────────────────────────────────────────────────────────────────

def render_badge(text: str, badge_class: str) -> str:
    return f'<span class="badge {badge_class}">{text}</span>'


def render_ingredient_tags(ingredients: list[str]) -> str:
    tags = "".join(
        f'<span class="ingredient-tag">{ing}</span>'
        for ing in ingredients
    )
    return f'<div class="ingredients-wrap">{tags}</div>'


def render_step(number: int, text: str) -> str:
    return (
        f'<div class="step-row">'
        f'<span class="step-num">{number}</span>'
        f'<span class="step-text">{text}</span>'
        f'</div>'
    )


def render_nutrition_card(nutrition_dict: dict) -> str:
    rows_data = [
        ("🔥", "Calories",      f'{nutrition_dict.get("calories", 0)} kcal'),
        ("💪", "Protein",       f'{nutrition_dict.get("protein_g", 0.0):.1f} g'),
        ("🍞", "Carbohydrates", f'{nutrition_dict.get("carbs_g", 0.0):.1f} g'),
        ("🧈", "Fat",           f'{nutrition_dict.get("fat_g", 0.0):.1f} g'),
        ("🌿", "Fiber",         f'{nutrition_dict.get("fiber_g", 0.0):.1f} g'),
    ]
    rows_html = "".join(
        f'<div style="display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid #1E2130;">'
        f'<span><span style="margin-right:8px;">{icon}</span>'
        f'<span style="font-family:\'Inter\',sans-serif;color:#8890A8;font-size:13px;">{key}</span></span>'
        f'<span style="font-family:\'Inter\',sans-serif;color:#EAEDF5;font-weight:700;font-size:13px;">{val}</span>'
        f'</div>'
        for icon, key, val in rows_data
    )
    return (
        f'<div class="nutrition-card">'
        f'<div style="font-family:\'Inter\',sans-serif;font-size:11px;font-weight:700;color:#00C896;text-transform:uppercase;margin-bottom:12px;">'
        f'📊 Nutrition per serving</div>'
        f'{rows_html}'
        f'</div>'
    )


def render_recipe_header(recipe: dict, card_number: int) -> str:
    accent   = f"card-accent-{card_number}"
    name     = recipe.get("name", "Unnamed Recipe")
    desc     = recipe.get("description", "")
    diff     = recipe.get("difficulty", "Medium")
    time_v   = recipe.get("time", "?")
    diff_cls = {
        "Easy":   "badge-easy",
        "Medium": "badge-medium",
        "Hard":   "badge-hard",
    }.get(diff, "badge-medium")

    halal_badge = render_badge("✅ HALAL CERTIFIED", "badge-halal")
    time_badge  = render_badge(f"⏱ {time_v} min",   "badge-time")
    diff_badge  = render_badge(f"📊 {diff}",          diff_cls)

    return (
        f'<div class="recipe-card {accent}">'
        f'<div class="card-title">{name}</div>'
        f'<div style="font-family:\'Inter\',sans-serif;font-size:14px;color:#8890A8;margin-bottom:14px;">{desc}</div>'
        f'<div class="badge-row">{halal_badge}{time_badge}{diff_badge}</div>'
    )
