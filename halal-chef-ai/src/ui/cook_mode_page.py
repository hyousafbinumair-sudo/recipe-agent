"""
src/ui/cook_mode_page.py

Immersive full-screen step-by-step cook mode (stage: "cook_mode").

Timer design (fix #4):
  - st.session_state stores: tsecs_N (remaining seconds), trun_N (bool),
    tstart_N (unix timestamp when timer was last started).
  - When running, we compute elapsed = now - tstart and subtract from the
    last-saved seconds.  This means a single time.sleep(1) + rerun tick
    advances the display WITHOUT blocking Streamlit's render thread for more
    than 1 second per cycle.
  - Pausing saves the remaining seconds so the next start continues correctly.
"""

from __future__ import annotations
import time

import streamlit as st

from src.tools.image_fetcher import render_image_or_placeholder, fetch_step_image
from src.ui.components import inject_css

_FOOTER = (
    '<div style="text-align:center;padding:40px 0 10px 0;">'
    '<span style="font-size:13px;color:#3A3D55;">'
    '🍽 Halal Chef AI — Powered by Hugging Face AI | All recipes are 100% Halal ✅'
    '</span></div>'
)


def _fmt_time(seconds: int) -> str:
    m, s = divmod(max(seconds, 0), 60)
    return f"{m:02d}:{s:02d}"


def cook_mode_page() -> None:
    inject_css()

    # ── Session-state guard ────────────────────────────────────────────────────
    recipe: dict | None = st.session_state.get("selected_recipe")
    if not recipe or not isinstance(recipe, dict):
        st.markdown(
            '<div style="text-align:center;padding:60px 20px;">'
            '<div style="font-size:56px;">🍽</div>'
            '<h3 style="color:#EAEDF5;margin:12px 0 6px;">No recipe selected</h3>'
            '<p style="color:#8890A8;">Go back and tap "Start Cooking" on a recipe.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.button("⬅️ Back to Results", key="no_recipe_back"):
            st.session_state.stage = "results"
            st.rerun()
        return

    steps: list[str] = recipe.get("steps") or []
    total_steps = len(steps)

    if total_steps == 0:
        st.markdown(
            '<div style="background:rgba(231,76,60,0.08);border:1px solid rgba(231,76,60,0.35);'
            'border-radius:12px;padding:20px 24px;margin:12px 0;">'
            '<p style="color:#F87171;font-weight:700;margin:0;">❌ This recipe has no steps.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.button("⬅️ Back", key="no_steps_back"):
            st.session_state.stage = "results"
            st.rerun()
        return

    current_step: int = max(0, min(int(st.session_state.get("cook_step", 0)), total_steps))

    # ── Estimate seconds per step ──────────────────────────────────────────────
    try:
        total_minutes = int(str(recipe.get("time", 30)).strip())
    except (ValueError, TypeError):
        total_minutes = 30
    secs_per_step = max(30, (total_minutes * 60) // total_steps)

    # ── Completion screen ──────────────────────────────────────────────────────
    if current_step >= total_steps:
        st.balloons()
        st.markdown(
            f'<div class="complete-banner">'
            f'<div class="complete-title">🎉 Recipe Complete!</div>'
            f'<p class="complete-sub">'
            f'You just made <strong>{recipe.get("name","")}</strong>.<br>'
            f'Enjoy your meal — and share it with friends! 🍽'
            f'</p></div>',
            unsafe_allow_html=True,
        )
        st.markdown("")
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🔄 Cook Again", key="cook_again", use_container_width=True):
                st.session_state.cook_step = 0
                for i in range(total_steps):
                    for k in [f"tsecs_{i}", f"trun_{i}", f"tstart_{i}"]:
                        st.session_state.pop(k, None)
                st.rerun()
        with col_b:
            if st.button("⬅️ Back to Recipes", key="complete_back", use_container_width=True):
                st.session_state.cook_step = 0
                st.session_state.stage = "results"
                st.rerun()
        st.markdown(_FOOTER, unsafe_allow_html=True)
        return

    step_text = steps[current_step]

    # ── Cook header card ───────────────────────────────────────────────────────
    progress_pct = int((current_step / total_steps) * 100)
    st.markdown(
        f'<div class="cook-header-card">'
        f'<p class="cook-step-counter">'
        f'Step {current_step + 1} of {total_steps} · {progress_pct}% complete'
        f'</p>'
        f'<h2 class="cook-recipe-name">{recipe.get("name","")}</h2>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # ── Progress bar ───────────────────────────────────────────────────────────
    st.progress(current_step / total_steps)
    st.markdown("")

    # ── Step image ─────────────────────────────────────────────────────────────
    try:
        with st.spinner("🖼 Loading recipe images..."):
            step_img_url = fetch_step_image(step_text)
        st.markdown(
            render_image_or_placeholder(
                step_img_url,
                alt=f"Step {current_step + 1}",
                style="width:100%;border-radius:16px;object-fit:cover;"
                      "max-height:340px;display:block;margin-bottom:18px;",
                placeholder_label="cook",
            ),
            unsafe_allow_html=True,
        )
    except Exception:
        st.markdown(
            render_image_or_placeholder(None, placeholder_label="cook"),
            unsafe_allow_html=True,
        )

    # ── Step text ──────────────────────────────────────────────────────────────
    st.markdown(
        f'<div class="cook-step-text">💬 {step_text}</div>',
        unsafe_allow_html=True,
    )

    # ── Timer ──────────────────────────────────────────────────────────────────
    st.markdown(
        '<hr class="section-sep"/>'
        '<p style="font-weight:700;color:#C8CEDE;font-size:14px;margin-bottom:12px;">'
        '⏱ Step Timer</p>',
        unsafe_allow_html=True,
    )

    t_key  = f"tsecs_{current_step}"
    r_key  = f"trun_{current_step}"
    ts_key = f"tstart_{current_step}"

    # Initialise state for this step
    if t_key not in st.session_state:
        st.session_state[t_key] = secs_per_step
    if r_key not in st.session_state:
        st.session_state[r_key] = False
    if ts_key not in st.session_state:
        st.session_state[ts_key] = None

    is_running: bool = st.session_state[r_key]
    remaining: int   = int(st.session_state[t_key])

    # ── Tick: if running, compute elapsed since last start and subtract ────────
    if is_running and st.session_state[ts_key] is not None:
        elapsed = int(time.time() - st.session_state[ts_key])
        new_remaining = max(0, remaining - elapsed)
        st.session_state[t_key]  = new_remaining
        st.session_state[ts_key] = time.time()   # reset reference point
        remaining = new_remaining
        if remaining <= 0:
            st.session_state[r_key]  = False
            st.session_state[ts_key] = None
            is_running = False

    # Display timer (updated on rerun)
    timer_slot = st.empty()
    timer_slot.markdown(
        f'<div class="timer-display">{_fmt_time(remaining)}</div>',
        unsafe_allow_html=True,
    )

    # Timer controls
    tc1, tc2, tc3 = st.columns(3)
    with tc1:
        lbl = "⏸ Pause" if is_running else "▶ Start Timer"
        if st.button(lbl, key=f"t_toggle_{current_step}", use_container_width=True):
            if not is_running:
                # Starting / resuming
                st.session_state[r_key]  = True
                st.session_state[ts_key] = time.time()
            else:
                # Pausing — save remaining, clear reference
                st.session_state[r_key]  = False
                st.session_state[ts_key] = None
            st.rerun()
    with tc2:
        if st.button("🔁 Reset", key=f"t_reset_{current_step}", use_container_width=True):
            st.session_state[t_key]  = secs_per_step
            st.session_state[r_key]  = False
            st.session_state[ts_key] = None
            st.rerun()
    with tc3:
        if st.button("⏭ Skip Timer", key=f"t_skip_{current_step}", use_container_width=True):
            st.session_state[t_key]  = 0
            st.session_state[r_key]  = False
            st.session_state[ts_key] = None
            st.rerun()

    # Auto-tick: sleep 1 second then rerun to update the display
    if is_running and remaining > 0:
        time.sleep(1)
        st.rerun()
    elif not is_running and remaining <= 0:
        st.success("✅ Time's up! Move to the next step when ready.")

    # ── Navigation ─────────────────────────────────────────────────────────────
    st.markdown('<hr class="section-sep"/>', unsafe_allow_html=True)
    nav_l, nav_r = st.columns(2)

    with nav_l:
        if st.button(
            "← Previous Step",
            key="prev_step",
            use_container_width=True,
            disabled=(current_step == 0),
        ):
            prev = current_step - 1
            st.session_state.cook_step = prev
            for k in [f"tsecs_{prev}", f"trun_{prev}", f"tstart_{prev}"]:
                st.session_state.pop(k, None)
            st.rerun()

    with nav_r:
        next_lbl = "Next Step →" if current_step < total_steps - 1 else "🏁 Finish Recipe"
        if st.button(next_lbl, key="next_step", use_container_width=True, type="primary"):
            st.session_state.cook_step = current_step + 1
            st.rerun()

    st.markdown("")
    if st.button("⬅️ Back to Recipes", key="cook_back", use_container_width=False):
        st.session_state.cook_step = 0
        st.session_state.stage = "results"
        st.rerun()

    st.markdown(_FOOTER, unsafe_allow_html=True)
