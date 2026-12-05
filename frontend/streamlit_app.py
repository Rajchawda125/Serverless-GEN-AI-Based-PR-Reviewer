"""Main entry point for the Serverless Generative AI-Based Pull Request Reviewer frontend."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Ensure `frontend/` is on sys.path whether run from project root or `frontend/`
FRONTEND_DIR = Path(__file__).resolve().parent
if str(FRONTEND_DIR) not in sys.path:
    sys.path.insert(0, str(FRONTEND_DIR))

from components.theme_styles import apply_card_surface_styles  # noqa: E402
from services.api_client import DEFAULT_BACKEND_URL  # noqa: E402

st.set_page_config(
    page_title="GenAI PR Reviewer",
    page_icon=":material/rate_review:",
    layout="wide",
)

apply_card_surface_styles()

# Initialize shared session state once
if "data_mode" not in st.session_state:
    st.session_state.data_mode = "sample_preview"
if "backend_url" not in st.session_state:
    st.session_state.backend_url = DEFAULT_BACKEND_URL
if "selected_pr_id" not in st.session_state:
    st.session_state.selected_pr_id = None
if "last_health_check" not in st.session_state:
    st.session_state.last_health_check = None

pages = {
    "dashboard": st.Page(
        "app_pages/dashboard.py",
        title="Dashboard",
        icon=":material/dashboard:",
        default=True,
    ),
    "pr_history": st.Page(
        "app_pages/pr_history.py",
        title="Pull Request History",
        icon=":material/history:",
    ),
    "review_details": st.Page(
        "app_pages/review_details.py",
        title="Review Details",
        icon=":material/rate_review:",
    ),
    "analytics": st.Page(
        "app_pages/analytics.py",
        title="Analytics",
        icon=":material/bar_chart:",
    ),
    "settings": st.Page(
        "app_pages/settings.py",
        title="Settings",
        icon=":material/settings:",
    ),
}
st.session_state.pages = pages

current_page = st.navigation(
    {
        "Monitoring": [
            pages["dashboard"],
            pages["pr_history"],
            pages["review_details"],
            pages["analytics"],
        ],
        "System": [
            pages["settings"],
        ],
    },
    position="sidebar",
)

with st.sidebar:
    st.markdown("### :material/rate_review: GenAI PR Reviewer")
    st.caption("Serverless AI Code Review Monitor")

    with st.container(border=True):
        st.caption("Supported languages")
        st.markdown(":green-badge[Python] :blue-badge[C++]")

        st.caption("Preview & backend mode")
        mode_choice = st.selectbox(
            "Data source",
            options=["sample_preview", "live_backend", "empty_preview"],
            index=["sample_preview", "live_backend", "empty_preview"].index(
                st.session_state.data_mode
            ),
            format_func=lambda m: {
                "sample_preview": "Sample Data (UI Preview)",
                "live_backend": "Live FastAPI Backend",
                "empty_preview": "Empty State (No Reviews)",
            }[m],
            label_visibility="collapsed",
            key="sidebar_data_mode",
        )
        if mode_choice != st.session_state.data_mode:
            st.session_state.data_mode = mode_choice
            st.rerun()

    health = st.session_state.get("last_health_check")
    if health and health.connected:
        st.caption(":green-badge[:material/cloud_done: Backend Connected]")
    else:
        st.caption(":gray-badge[:material/cloud_off: Backend Placeholder]")

st.title(current_page.title, icon=current_page.icon)
current_page.run()
