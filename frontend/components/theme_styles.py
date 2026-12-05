"""Sage Green palette constants, subtle card styling, and preview notices."""

from __future__ import annotations

import streamlit as st

SAGE_PALETTE = {
    "primary": "#A3B18A",
    "secondary": "#DDE5D5",
    "background": "#F5F6F0",
    "dark_sage": "#718873",
    "card_bg": "#FFFFFF",
    "text": "#354638",
    "muted_text": "#5E7061",
    "border": "#D5DEC9",
    "high": "#B84A4A",
    "medium": "#C27D38",
    "low": "#5A7D5C",
    "python": "#4F6652",
    "cpp": "#8FA68E",
}


def apply_card_surface_styles() -> None:
    """Apply subtle rounded white card surfaces and shadows matching the Sage Green spec.

    Colors, fonts, and sidebar theming live in `.streamlit/config.toml`; this minimal
    style block elevates bordered containers and metrics onto `#FFFFFF` cards with
    soft shadows and clean spacing.
    """
    st.html(
        """
        <style>
        /* White card surface with rounded corners and subtle shadow for bordered containers */
        [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF;
            border: 1px solid #D5DEC9;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(53, 70, 56, 0.06);
        }

        /* Metric cards on crisp white surface */
        [data-testid="stMainBlockContainer"] [data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #D5DEC9;
            border-radius: 12px;
            padding: 1rem 1.15rem;
            box-shadow: 0 2px 8px rgba(53, 70, 56, 0.05);
        }

        /* Subtle card styling inside the sage green sidebar */
        [data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #EDF1E7;
            border: 1px solid #C2CEB5;
            border-radius: 10px;
        }
        </style>
        """
    )


def render_data_mode_banner(is_sample_preview: bool, error_message: str | None) -> None:
    """Display a subtle, honest indicator when showing sample preview data or offline state."""
    if error_message:
        st.warning(
            f"{error_message} Switch to **Sample Data (UI Preview)** in Settings or the sidebar to preview the UI.",
            icon=":material/cloud_off:",
        )
    elif is_sample_preview:
        st.caption(
            ":gray-badge[Sample UI Preview] Showing clearly labelled sample Python & C++ "
            "review data for frontend preview. Connect a FastAPI backend in **Settings** for live GitHub PR data."
        )
