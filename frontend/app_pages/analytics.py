"""Analytics page: Severity breakdown, Python vs C++ comparison, repo stats, and trends."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.charts import (
    build_language_severity_chart,
    build_repository_stats_chart,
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
        title="No analytics data available",
        description=(
            "Analytics charts for severity distribution, language comparisons, "
            "repositories, and review trends will populate once reviews exist."
        ),
        icon=":material/analytics:",
        hint="Enable Sample Data (UI Preview) in Settings to explore analytics charts.",
    )
else:
    metrics = compute_dashboard_metrics(reviews)
    critical_rate = (
        round((metrics.critical_issues / metrics.total_issues) * 100, 1)
        if metrics.total_issues > 0
        else 0.0
    )
    avg_issues = (
        round(metrics.total_issues / metrics.reviewed_prs, 1)
        if metrics.reviewed_prs > 0
        else 0.0
    )
    py_share = round((metrics.python_prs / metrics.total_prs) * 100) if metrics.total_prs else 0
    cpp_share = 100 - py_share if metrics.total_prs else 0

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Avg issues / reviewed PR", f"{avg_issues}", border=True)
    with m2:
        st.metric("Critical issue share", f"{critical_rate}%", border=True)
    with m3:
        st.metric("Python PR share", f"{py_share}%", delta=f"{metrics.python_prs} PRs", delta_color="off", border=True)
    with m4:
        st.metric("C++ PR share", f"{cpp_share}%", delta=f"{metrics.cpp_prs} PRs", delta_color="off", border=True)

    st.space("small")

    row1_col1, row1_col2 = st.columns(2)
    with row1_col1:
        with st.container(border=True):
            st.subheader("Issues by severity", icon=":material/bug_report:")
            st.caption("Share of High, Medium, and Low findings across all reviewed PRs.")
            st.altair_chart(build_severity_breakdown_chart(reviews))

            sev_rows = []
            for sev in ("High", "Medium", "Low"):
                count = sum(pr.count_by_severity(sev) for pr in reviews)
                pct = round((count / metrics.total_issues) * 100, 1) if metrics.total_issues else 0.0
                sev_rows.append({"Severity": sev, "Count": count, "Share (%)": pct})
            st.dataframe(pd.DataFrame(sev_rows), hide_index=True)

    with row1_col2:
        with st.container(border=True):
            st.subheader("Python vs C++ analysis", icon=":material/code:")
            st.caption("Severity breakdown comparing Python and C++ pull requests.")
            st.altair_chart(build_language_severity_chart(reviews))

            lang_rows = []
            for lang in ("Python", "C++"):
                lang_prs = [pr for pr in reviews if pr.language == lang]
                reviewed_count = sum(1 for pr in lang_prs if pr.status == "Reviewed")
                issues_count = sum(pr.issue_count for pr in lang_prs)
                crit_count = sum(pr.critical_count for pr in lang_prs)
                lang_rows.append(
                    {
                        "Language": lang,
                        "PRs": len(lang_prs),
                        "Reviewed": reviewed_count,
                        "Issues": issues_count,
                        "Critical": crit_count,
                    }
                )
            st.dataframe(pd.DataFrame(lang_rows), hide_index=True)

    row2_col1, row2_col2 = st.columns(2)
    with row2_col1:
        with st.container(border=True):
            st.subheader("Repository-wise statistics", icon=":material/folder:")
            st.caption("Issue distribution across monitored GitHub repositories.")
            st.altair_chart(build_repository_stats_chart(reviews))

            repo_summary = {}
            for pr in reviews:
                entry = repo_summary.setdefault(
                    pr.repository,
                    {
                        "Repository": pr.repository,
                        "Language": pr.language,
                        "Total PRs": 0,
                        "Reviewed": 0,
                        "Issues": 0,
                        "Critical": 0,
                    },
                )
                entry["Total PRs"] += 1
                if pr.status == "Reviewed":
                    entry["Reviewed"] += 1
                entry["Issues"] += pr.issue_count
                entry["Critical"] += pr.critical_count
            st.dataframe(
                pd.DataFrame(list(repo_summary.values())).sort_values("Issues", ascending=False),
                hide_index=True,
            )

    with row2_col2:
        with st.container(border=True):
            st.subheader("Review trends", icon=":material/trending_up:")
            st.caption("Daily timeline of pull requests reviewed and issues identified.")
            st.altair_chart(build_review_trends_chart(reviews))

            trend_rows = []
            for pr in sorted(reviews, key=lambda item: item.reviewed_at, reverse=True):
                trend_rows.append(
                    {
                        "Date": pr.reviewed_at.strftime("%Y-%m-%d"),
                        "Repository": pr.repository.split("/")[-1],
                        "PR #": pr.pr_number,
                        "Issues": pr.issue_count,
                    }
                )
            st.dataframe(
                pd.DataFrame(trend_rows),
                hide_index=True,
                column_config={"PR #": st.column_config.NumberColumn("PR #", format="#%d")},
            )
