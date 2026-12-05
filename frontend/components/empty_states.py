"""Reusable empty state components for when no PR reviews or filter matches exist."""

from __future__ import annotations

import streamlit as st


def render_empty_state(
    title: str,
    description: str,
    icon: str = ":material/rate_review:",
    hint: str | None = None,
) -> None:
    """Render a clean, centered empty-state card."""
    with st.container(border=True):
        st.space("small")
        st.markdown(f"### {icon} {title}", text_alignment="center")
        st.markdown(description, text_alignment="center")
        if hint:
            st.caption(hint, text_alignment="center")
        st.space("small")
