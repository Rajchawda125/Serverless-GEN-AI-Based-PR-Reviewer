"""Settings page: Application info, supported languages, and backend connection placeholder."""

from __future__ import annotations

import streamlit as st

from services.api_client import BackendAPIClient, DEFAULT_BACKEND_URL

MODE_LABELS = {
    "sample_preview": "Sample Data (UI Preview)",
    "live_backend": "Live Backend (FastAPI)",
    "empty_preview": "Empty State (No Reviews)",
}

col_left, col_right = st.columns(2)

with col_left:
    with st.container(border=True):
        st.subheader("Application information", icon=":material/info:")
        st.table(
            {
                "Project": "**Serverless Generative AI-Based Pull Request Reviewer**",
                "Component": "Frontend Monitoring Dashboard (Streamlit)",
                "Version": "0.1.0 (Minor Project Preview)",
                "Theme": ":green-badge[Sage Green]",
                "Workflow": "Automated reviews execute via GitHub integration; this UI monitors results.",
            },
            border="horizontal",
        )

    with st.container(border=True):
        st.subheader("Supported languages", icon=":material/code:")
        st.caption("Languages currently supported for AI pull request monitoring:")
        st.table(
            {
                ":green-badge[Python]": "Security checks, exception handling, resource management, typing, and performance.",
                ":blue-badge[C++]": "Memory safety, pointer lifetimes, buffer bounds, concurrency ordering, and modern C++ checks.",
            },
            border="horizontal",
        )

with col_right:
    with st.container(border=True):
        st.subheader("Backend connection status", icon=":material/api:")
        st.caption(
            "Configure the future FastAPI backend endpoint. No backend or database "
            "logic runs inside this Streamlit frontend."
        )

        new_url = st.text_input(
            "FastAPI base URL",
            value=st.session_state.backend_url,
            placeholder=DEFAULT_BACKEND_URL,
            key="settings_backend_url_input",
        )
        if new_url != st.session_state.backend_url:
            st.session_state.backend_url = new_url.strip() or DEFAULT_BACKEND_URL

        selected_mode = st.segmented_control(
            "Active data source mode",
            options=list(MODE_LABELS.keys()),
            format_func=lambda m: MODE_LABELS[m],
            default=st.session_state.data_mode,
            key="settings_data_mode_control",
        )
        if selected_mode and selected_mode != st.session_state.data_mode:
            st.session_state.data_mode = selected_mode
            st.rerun()

        btn_c1, btn_c2 = st.columns(2)
        with btn_c1:
            test_clicked = st.button(
                "Test backend connection",
                icon=":material/refresh:",
                type="primary",
                width="stretch",
            )
        with btn_c2:
            if st.button("Reset to default URL", width="stretch"):
                st.session_state.backend_url = DEFAULT_BACKEND_URL
                st.session_state.last_health_check = None
                st.rerun()

        if test_clicked:
            client = BackendAPIClient(base_url=st.session_state.backend_url)
            st.session_state.last_health_check = client.check_health()

        health = st.session_state.get("last_health_check")
        st.space("small")
        if health is None:
            st.markdown(
                ":orange-badge[:material/cloud_off: Not Connected (Placeholder)] "
                f"Target endpoint: `{st.session_state.backend_url}/health`"
            )
            st.caption("Click **Test backend connection** when your FastAPI service is running.")
        elif health.connected:
            st.markdown(
                f":green-badge[:material/cloud_done: {health.status_label}] "
                f"Latency: **{health.latency_ms} ms**"
            )
            st.caption(health.message)
        else:
            st.markdown(f":orange-badge[:material/cloud_off: {health.status_label}]")
            st.caption(health.message)

        with st.expander("Future FastAPI integration contract", icon=":material/data_object:"):
            st.markdown(
                """
                Expected JSON endpoints in `services/api_client.py`:
                - `GET /health` — Backend readiness & status check
                - `GET /api/v1/pull-requests` — List of `PullRequestReview` objects
                - `GET /api/v1/pull-requests/{pr_id}` — Detailed PR review & `ReviewIssue` items
                """
            )
