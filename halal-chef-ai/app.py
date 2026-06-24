import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the project directory (where app.py lives)
_env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=_env_path, override=True)
os.environ["HF_TOKEN"] = os.getenv("HF_TOKEN", "")
os.environ["UNSPLASH_ACCESS_KEY"] = os.getenv("UNSPLASH_ACCESS_KEY", "")

import streamlit as st

from src.ui.input_page import input_page
from src.ui.results_page import results_page
from src.ui.cook_mode_page import cook_mode_page
from src.ui.saved_page import saved_page
from src.ui.components import inject_css
from src.memory.session_store import get_saved_recipes

# ── Page configuration ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="🍽 Halal Chef AI",
    page_icon="🍽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS (runs on every page) ──────────────────────────────────────────
inject_css()

# ── Session state defaults ────────────────────────────────────────────────────
_DEFAULTS: dict = {
    "stage":           "input",
    "ingredients":     [],
    "cuisine":         "Any",
    "results":         [],
    "error":           None,
    "loading":         False,
    "selected_recipe": None,
    "cook_step":       0,
    "language":        "English",
    "servings":        2,
    "saved_recipes":   [],
}
for _k, _v in _DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    # Logo
    st.markdown(
        '<div style="text-align:center;padding:16px 0 10px 0;">'
        '<span style="font-size:40px;">🍽</span><br>'
        '<span style="font-size:20px;font-weight:800;color:#EAEDF5;">Halal Chef AI</span>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<hr style="border:none;border-top:1px solid #2A2D3E;margin:0 0 8px 0;"/>',
        unsafe_allow_html=True,
    )

    # ── Navigation — rendered purely as styled HTML links + invisible buttons ──
    saved_count = len(get_saved_recipes())
    nav_items = [
        ("🔍", "Find Recipes",                   "input"),
        ("✨", "Recipe Results",                  "results"),
        ("🍳", "Cook Mode",                       "cook_mode"),
        ("❤️", f"Saved Recipes ({saved_count})",  "saved"),
    ]



    for icon, label, target_stage in nav_items:
        is_active = st.session_state.stage == target_stage
        bg     = "rgba(0,200,150,0.12)" if is_active else "rgba(255,255,255,0.03)"
        border = "1px solid #00C896"    if is_active else "1px solid #2A2D3E"
        color  = "#00C896"              if is_active else "#C8CEDE"

        st.markdown(
            f'<div style="background:{bg};border:{border};border-radius:10px;'
            f'padding:10px 14px;cursor:pointer;transition:all 0.2s;">'
            f'<span style="font-size:16px;">{icon}</span>'
            f'&nbsp;&nbsp;<span style="font-size:14px;font-weight:600;color:{color};">{label}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
        if st.button(label, key=f"nav_{target_stage}", use_container_width=True):
            st.session_state.stage = target_stage
            st.rerun()

    st.markdown(
        '<hr style="border:none;border-top:1px solid #2A2D3E;margin:12px 0;"/>',
        unsafe_allow_html=True,
    )

    # ── How it works ──────────────────────────────────────────────────────────
    st.markdown(
        '<p style="font-size:11px;font-weight:700;letter-spacing:0.1em;'
        'text-transform:uppercase;color:#00C896;margin-bottom:10px;">'
        'How It Works</p>',
        unsafe_allow_html=True,
    )
    steps_html = "".join(
        f'<div style="display:flex;gap:10px;align-items:flex-start;margin-bottom:10px;">'
        f'<span style="background:#00C896;color:#000;border-radius:50%;'
        f'min-width:20px;height:20px;'
        f'display:inline-flex;align-items:center;justify-content:center;font-size:11px;'
        f'font-weight:700;flex-shrink:0;">{n}</span>'
        f'<span style="font-size:13px;color:#8890A8;line-height:1.4;">{txt}</span>'
        f'</div>'
        for n, txt in [
            (1, "Enter ingredients or scan a photo"),
            (2, "Choose cuisine &amp; servings"),
            (3, "Get 3 AI-crafted halal recipes"),
        ]
    )
    st.markdown(steps_html, unsafe_allow_html=True)

    st.markdown(
        '<hr style="border:none;border-top:1px solid #2A2D3E;margin:12px 0;"/>',
        unsafe_allow_html=True,
    )

    # ── About expander ────────────────────────────────────────────────────────
    with st.expander("ℹ️ About Halal Chef AI"):
        st.markdown(
            """
**Halal Chef AI** is an intelligent recipe assistant that:

- 🥘 Generates **3 unique halal recipes** from your ingredients
- ✅ **Filters haram ingredients** and suggests halal substitutes
- 🌍 Translates recipes to **Urdu** and **Arabic**
- 📊 Estimates **nutrition info** per serving
- 📱 Lets you **share recipes on WhatsApp**
- 🍳 Guides you step-by-step in **Cook Mode**

All recipes contain **zero haram ingredients**.

---
**Powered by:**
- 🤖 [Hugging Face](https://huggingface.co) (free Inference API)
- 🖼 [Unsplash](https://unsplash.com/developers) (free tier)
            """,
            unsafe_allow_html=False,
        )

    st.markdown(
        '<p style="font-size:11px;color:#3A3D55;text-align:center;margin-top:16px;">'
        '© 2025 Halal Chef AI</p>',
        unsafe_allow_html=True,
    )

# ── Page routing ──────────────────────────────────────────────────────────────
stage = st.session_state.stage

if stage == "input":
    input_page()
elif stage == "results":
    results_page()
elif stage == "cook_mode":
    cook_mode_page()
elif stage == "saved":
    saved_page()
else:
    # Safety net: unknown stage → reset to input
    st.session_state.stage = "input"
    st.rerun()
