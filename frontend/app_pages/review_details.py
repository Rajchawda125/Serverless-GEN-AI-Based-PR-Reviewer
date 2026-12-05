"""Review Details page: PR metadata, AI summary, severity-filtered issues, and GitHub link."""

from __future__ import annotations

import streamlit as st

from components.cards import render_issue_card, render_pr_header_card
from components.empty_states import render_empty_state
from components.theme_styles import render_data_mode_banner
from services.api_client import load_reviews

reviews, is_sample, error_msg = load_reviews(
    mode=st.session_state.data_mode,
    backend_url=st.session_state.backend_url,
)

render_data_mode_banner(is_sample, error_msg)

if not reviews:
    render_empty_state(
        title="No pull request selected",
        description=(
            "There are currently no pull request reviews available to inspect."
        ),
        icon=":material/rate_review:",
        hint="Enable Sample Data (UI Preview) in Settings or connect your FastAPI backend.",
    )
else:
    ordered_reviews = sorted(reviews, key=lambda pr: pr.reviewed_at, reverse=True)
    valid_ids = [pr.id for pr in ordered_reviews]
    current_id = st.session_state.get("selected_pr_id")
    if current_id not in valid_ids:
        current_id = valid_ids[0]
        st.session_state.selected_pr_id = current_id

    selected_id = st.selectbox(
        "Select pull request",
        options=valid_ids,
        index=valid_ids.index(current_id),
        format_func=lambda pid: next(
            f"{p.repository} #{p.pr_number} ({p.language}) — {p.title}"
            for p in ordered_reviews
            if p.id == pid
        ),
        key="review_details_pr_selector",
    )
    st.session_state.selected_pr_id = selected_id
    selected_pr = next(pr for pr in ordered_reviews if pr.id == selected_id)

    render_pr_header_card(selected_pr)

    with st.container(border=True):
        st.subheader("Review summary", icon=":material/description:")
        st.write(selected_pr.summary)

        s1, s2, s3, s4 = st.columns(4)
        with s1:
            st.metric("Total issues", selected_pr.issue_count)
        with s2:
            st.metric("High severity", selected_pr.count_by_severity("High"))
        with s3:
            st.metric("Medium severity", selected_pr.count_by_severity("Medium"))
        with s4:
            st.metric("Low severity", selected_pr.count_by_severity("Low"))

    st.subheader("Issues found", icon=":material/bug_report:")

    if selected_pr.status in ("Pending", "In Progress"):
        render_empty_state(
            title=f"Review status: {selected_pr.status}",
            description=(
                "The automated Serverless GenAI code review has not finished yet. "
                "File-level issues and AI recommendations will appear here once completed."
            ),
            icon=":material/schedule:",
        )
    elif selected_pr.issue_count == 0:
        render_empty_state(
            title="No issues detected",
            description="The AI reviewer did not flag any High, Medium, or Low issues in this pull request.",
            icon=":material/check_circle:",
        )
    else:
        severity_filter = st.pills(
            "Filter by severity",
            options=["High", "Medium", "Low"],
            default=["High", "Medium", "Low"],
            selection_mode="multi",
            key="review_details_severity_filter",
        )

        visible_issues = [
            issue
            for issue in selected_pr.issues
            if not severity_filter or issue.severity in severity_filter
        ]

        if not visible_issues:
            render_empty_state(
                title="No issues match selected severity",
                description="Select at least one severity level above to view flagged findings.",
                icon=":material/filter_list:",
            )
        else:
            severity_rank = {"High": 0, "Medium": 1, "Low": 2}
            visible_issues.sort(key=lambda item: (severity_rank.get(item.severity, 3), item.line_number))
            for idx, issue in enumerate(visible_issues, start=1):
                render_issue_card(issue, index=idx)
