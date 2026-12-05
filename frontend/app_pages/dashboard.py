"""Dashboard overview page: KPIs, Python vs C++ stats, charts, and recent reviews."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.cards import render_kpi_row
from components.charts import (
    build_language_comparison_chart,
    build_review_trends_chart,
    build_severity_breakdown_chart,
)
from components.empty_states import render_empty_state
from components.theme_styles import render_data_mode_banner
from services.api_client import compute_dashboard_metrics, load_reviews

reviews, is_sample, error_msg = load_reviews(
    mode=st.session_state.data_mode,
    backend_url=st.session_state.backend_url,
)

render_data_mode_banner(is_sample, error_msg)

if not reviews:
    render_empty_state(
        title="No pull request reviews available",
        description=(
            "Once your GitHub integration triggers automated AI code reviews, "
            "summaries and metrics will appear on this dashboard."
        ),
        icon=":material/rate_review:",
        hint="Tip: Switch to Sample Data (UI Preview) in Settings or the sidebar to preview the dashboard.",
    )
else:
    metrics = compute_dashboard_metrics(reviews)
    render_kpi_row(metrics)

    st.space("small")

    col_left, col_right = st.columns([3, 2])
    with col_left:
        with st.container(border=True):
            st.subheader("Python vs C++ review statistics", icon=":material/code:")
            st.caption("Comparison of pull requests analyzed and issues flagged by language.")
            st.altair_chart(build_language_comparison_chart(reviews))
            stat_c1, stat_c2 = st.columns(2)
            with stat_c1:
                st.caption("Python")
                st.markdown(f"**{metrics.python_prs} PRs** · {metrics.python_issues} issues")
            with stat_c2:
                st.caption("C++")
                st.markdown(f"**{metrics.cpp_prs} PRs** · {metrics.cpp_issues} issues")

    with col_right:
        with st.container(border=True):
            st.subheader("Issues by severity", icon=":material/bug_report:")
            st.caption("Distribution of High, Medium, and Low severity findings.")
            st.altair_chart(build_severity_breakdown_chart(reviews))
            high_cnt = sum(pr.count_by_severity("High") for pr in reviews)
            med_cnt = sum(pr.count_by_severity("Medium") for pr in reviews)
            low_cnt = sum(pr.count_by_severity("Low") for pr in reviews)
            st.markdown(
                f":red-badge[High: {high_cnt}] "
                f":orange-badge[Medium: {med_cnt}] "
                f":green-badge[Low: {low_cnt}]"
            )

    with st.container(border=True):
        st.subheader("Review activity trend", icon=":material/trending_up:")
        st.caption("Pull requests reviewed and issues flagged over time.")
        st.altair_chart(build_review_trends_chart(reviews))

    with st.container(border=True):
        header_c1, header_c2 = st.columns([3, 1], vertical_alignment="center")
        with header_c1:
            st.subheader("Recent reviews", icon=":material/history:")
            st.caption("Latest pull requests processed by the Serverless GenAI Reviewer.")
        with header_c2:
            if st.button("View all history", icon=":material/arrow_forward:", width="stretch"):
                st.switch_page(st.session_state.pages["pr_history"])

        sorted_reviews = sorted(reviews, key=lambda pr: pr.reviewed_at, reverse=True)[:5]
        recent_df = pd.DataFrame(
            [
                {
                    "Repository": pr.repository,
                    "PR #": pr.pr_number,
                    "Title": pr.title,
                    "Language": pr.language,
                    "Status": pr.status,
                    "Issues": pr.issue_count,
                    "Critical": pr.critical_count,
                    "Date": pr.reviewed_at,
                }
                for pr in sorted_reviews
            ]
        )

        st.dataframe(
            recent_df,
            hide_index=True,
            column_config={
                "PR #": st.column_config.NumberColumn("PR #", format="#%d"),
                "Issues": st.column_config.NumberColumn("Issues"),
                "Critical": st.column_config.NumberColumn("Critical"),
                "Date": st.column_config.DatetimeColumn("Date", format="MMM DD, YYYY"),
            },
        )

        pick_col, btn_col = st.columns([4, 1], vertical_alignment="bottom")
        with pick_col:
            selected_recent_id = st.selectbox(
                "Inspect a recent review",
                options=[pr.id for pr in sorted_reviews],
                format_func=lambda pid: next(
                    f"{p.repository} #{p.pr_number} — {p.title}"
                    for p in sorted_reviews
                    if p.id == pid
                ),
                key="dashboard_recent_pick",
            )
        with btn_col:
            if st.button(
                "Open review",
                icon=":material/visibility:",
                type="primary",
                key="dashboard_open_review",
                width="stretch",
            ):
                st.session_state.selected_pr_id = selected_recent_id
                st.switch_page(st.session_state.pages["review_details"])
