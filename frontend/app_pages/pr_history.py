"""Pull Request History page with filtering and direct inspection navigation."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.empty_states import render_empty_state
from components.theme_styles import render_data_mode_banner
from services.api_client import load_reviews

if st.session_state.pop("_navigate_to_details", False):
    st.switch_page(st.session_state.pages["review_details"])

reviews, is_sample, error_msg = load_reviews(
    mode=st.session_state.data_mode,
    backend_url=st.session_state.backend_url,
)

render_data_mode_banner(is_sample, error_msg)

if not reviews:
    render_empty_state(
        title="No pull request history yet",
        description=(
            "Pull requests reviewed through GitHub webhooks will appear here with "
            "repository, language, status, and issue counts."
        ),
        icon=":material/history:",
        hint="Switch to Sample Data (UI Preview) in Settings to preview the table layout.",
    )
else:
    repos = sorted({pr.repository for pr in reviews})
    statuses = ["Reviewed", "In Progress", "Pending", "Failed"]

    with st.container(border=True):
        st.markdown("**Filter pull requests** :material/filter_list:")
        f1, f2, f3, f4 = st.columns([2.2, 1.8, 1.3, 1.7])
        with f1:
            search_query = st.text_input(
                "Search PR title, repo, or number",
                placeholder="e.g. arena, #214, webhook",
                key="history_search",
            )
        with f2:
            selected_repos = st.multiselect(
                "Repository",
                options=repos,
                default=[],
                placeholder="All repositories",
                key="history_repos",
            )
        with f3:
            selected_lang = st.segmented_control(
                "Language",
                options=["All", "Python", "C++"],
                default="All",
                key="history_language",
            )
        with f4:
            selected_statuses = st.multiselect(
                "Review status",
                options=statuses,
                default=[],
                placeholder="All statuses",
                key="history_statuses",
            )

    filtered = []
    q = search_query.strip().lower()
    for pr in sorted(reviews, key=lambda item: item.reviewed_at, reverse=True):
        if selected_repos and pr.repository not in selected_repos:
            continue
        if selected_lang and selected_lang != "All" and pr.language != selected_lang:
            continue
        if selected_statuses and pr.status not in selected_statuses:
            continue
        if q:
            haystack = f"{pr.repository} #{pr.pr_number} {pr.title} {pr.author}".lower()
            if q not in haystack:
                continue
        filtered.append(pr)

    if not filtered:
        render_empty_state(
            title="No matching pull requests",
            description="None of the pull requests match your current search or filter criteria.",
            icon=":material/search:",
            hint="Clear one or more filters above to view available pull requests.",
        )
    else:
        st.caption(f"Showing **{len(filtered)}** of **{len(reviews)}** pull requests")

        table_df = pd.DataFrame(
            [
                {
                    "Repository": pr.repository,
                    "PR Number": pr.pr_number,
                    "PR Title": pr.title,
                    "Language": pr.language,
                    "Review Status": pr.status,
                    "Issues": pr.issue_count,
                    "Critical": pr.critical_count,
                    "Date": pr.reviewed_at,
                    "GitHub PR": pr.github_url,
                    "Inspect": ":material/visibility: Details",
                }
                for pr in filtered
            ]
        )

        def _handle_inspect_click() -> None:
            click = st.session_state.get("history_inspect_btn")
            if click is not None and click.row is not None:
                st.session_state.selected_pr_id = filtered[click.row].id
                st.session_state._navigate_to_details = True

        with st.container(border=True):
            st.dataframe(
                table_df,
                hide_index=True,
                column_config={
                    "PR Number": st.column_config.NumberColumn("PR #", format="#%d"),
                    "PR Title": st.column_config.TextColumn("PR Title", width="large"),
                    "Issues": st.column_config.NumberColumn("Issues"),
                    "Critical": st.column_config.NumberColumn("Critical"),
                    "Date": st.column_config.DatetimeColumn("Date", format="MMM DD, YYYY"),
                    "GitHub PR": st.column_config.LinkColumn("GitHub", display_text="Open PR"),
                    "Inspect": st.column_config.ButtonColumn(
                        "Review",
                        on_click=_handle_inspect_click,
                        key="history_inspect_btn",
                    ),
                },
            )

        with st.container(border=True):
            sel_col, go_col = st.columns([4, 1], vertical_alignment="bottom")
            with sel_col:
                chosen_pr_id = st.selectbox(
                    "Select pull request to view full AI review",
                    options=[pr.id for pr in filtered],
                    format_func=lambda pid: next(
                        f"{p.repository} #{p.pr_number} — {p.title}"
                        for p in filtered
                        if p.id == pid
                    ),
                    key="history_pr_select",
                )
            with go_col:
                if st.button(
                    "Open details",
                    icon=":material/rate_review:",
                    type="primary",
                    key="history_open_details",
                    width="stretch",
                ):
                    st.session_state.selected_pr_id = chosen_pr_id
                    st.switch_page(st.session_state.pages["review_details"])
