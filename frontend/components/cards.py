"""Reusable cards, KPI rows, and status/severity badges."""

from __future__ import annotations

import streamlit as st

from services.schemas import DashboardMetrics, PullRequestReview, ReviewIssue

SEVERITY_BADGE_MAP: dict[str, str] = {
    "High": ":red-badge[:material/error: High]",
    "Medium": ":orange-badge[:material/warning: Medium]",
    "Low": ":green-badge[:material/info: Low]",
}

STATUS_BADGE_MAP: dict[str, str] = {
    "Reviewed": ":green-badge[:material/check_circle: Reviewed]",
    "In Progress": ":blue-badge[:material/schedule: In Progress]",
    "Pending": ":orange-badge[:material/schedule: Pending]",
    "Failed": ":red-badge[:material/error: Failed]",
}

LANGUAGE_BADGE_MAP: dict[str, str] = {
    "Python": ":green-badge[:material/code: Python]",
    "C++": ":blue-badge[:material/terminal: C++]",
}


def render_kpi_row(metrics: DashboardMetrics) -> None:
    """Render the four primary KPI cards on the main Dashboard."""
    completion_pct = (
        round((metrics.reviewed_prs / metrics.total_prs) * 100)
        if metrics.total_prs > 0
        else 0
    )
    avg_issues = (
        round(metrics.total_issues / metrics.reviewed_prs, 1)
        if metrics.reviewed_prs > 0
        else 0.0
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            label="Total pull requests",
            value=f"{metrics.total_prs}",
            delta=f"{metrics.python_prs} Python · {metrics.cpp_prs} C++",
            delta_color="off",
            border=True,
        )
    with col2:
        st.metric(
            label="Reviewed pull requests",
            value=f"{metrics.reviewed_prs}",
            delta=f"{completion_pct}% coverage",
            delta_color="normal",
            border=True,
        )
    with col3:
        st.metric(
            label="Total issues found",
            value=f"{metrics.total_issues}",
            delta=f"{avg_issues} avg / reviewed PR",
            delta_color="off",
            border=True,
        )
    with col4:
        st.metric(
            label="Critical issues (High)",
            value=f"{metrics.critical_issues}",
            delta="Requires immediate review" if metrics.critical_issues > 0 else "No critical blockers",
            delta_color="inverse" if metrics.critical_issues > 0 else "normal",
            border=True,
        )


def render_pr_header_card(pr: PullRequestReview) -> None:
    """Render the Pull Request metadata & GitHub link card on Review Details."""
    with st.container(border=True):
        top_left, top_right = st.columns([4, 1], vertical_alignment="center")
        with top_left:
            st.caption(f":material/folder: {pr.repository}  ·  PR #{pr.pr_number}")
            st.subheader(pr.title)
            lang_badge = LANGUAGE_BADGE_MAP.get(pr.language, pr.language)
            status_badge = STATUS_BADGE_MAP.get(pr.status, pr.status)
            st.markdown(f"{lang_badge} {status_badge}")
        with top_right:
            st.link_button(
                "View on GitHub",
                url=pr.github_url,
                icon=":material/open_in_new:",
                type="primary",
                width="stretch",
            )

        st.space("small")
        meta1, meta2, meta3, meta4 = st.columns(4)
        with meta1:
            st.caption("Author")
            st.markdown(f"**@{pr.author}**")
        with meta2:
            st.caption("Source branch")
            st.markdown(f"`{pr.branch}`")
        with meta3:
            st.caption("Files changed")
            st.markdown(f"**{pr.files_changed} files**")
        with meta4:
            st.caption("Reviewed date")
            st.markdown(f"**{pr.reviewed_at.strftime('%b %d, %Y · %H:%M UTC')}**")


def render_issue_card(issue: ReviewIssue, index: int) -> None:
    """Render an individual AI code review issue with file, line, and recommendation."""
    severity_badge = SEVERITY_BADGE_MAP.get(issue.severity, issue.severity)
    with st.container(border=True):
        header_col, meta_col = st.columns([3, 2], vertical_alignment="center")
        with header_col:
            st.markdown(f"**#{index}. {issue.title}**")
        with meta_col:
            st.markdown(
                f"{severity_badge} :gray-badge[{issue.category}]",
                text_alignment="right",
            )

        st.markdown(
            f":material/code: `{issue.file_name}` · **Line {issue.line_number}**"
        )
        st.write(issue.description)

        with st.container(border=False):
            st.markdown(
                f":material/rate_review: **AI recommendation:** {issue.recommendation}"
            )
