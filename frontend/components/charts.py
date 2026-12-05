"""Altair visualization builders styled with the Sage Green palette."""

from __future__ import annotations

import altair as alt
import pandas as pd

from components.theme_styles import SAGE_PALETTE
from services.schemas import PullRequestReview

AXIS_CONFIG = {
    "labelColor": SAGE_PALETTE["text"],
    "titleColor": SAGE_PALETTE["text"],
    "gridColor": "#E7ECE0",
    "domainColor": "#C8D3BC",
}


def _style_chart(chart: alt.Chart, height: int = 280) -> alt.Chart:
    """Apply consistent Sage Green typography and clean borders to an Altair chart."""
    return (
        chart.properties(height=height)
        .configure_view(strokeWidth=0, fill="transparent")
        .configure_axis(**AXIS_CONFIG)
        .configure_legend(
            labelColor=SAGE_PALETTE["text"],
            titleColor=SAGE_PALETTE["text"],
            orient="bottom",
        )
    )


def build_language_comparison_chart(reviews: list[PullRequestReview]) -> alt.Chart:
    """Grouped bar chart comparing Python vs C++ PR counts and issues found."""
    rows = []
    for lang in ("Python", "C++"):
        lang_prs = [pr for pr in reviews if pr.language == lang]
        rows.append({"Language": lang, "Metric": "Pull Requests", "Count": len(lang_prs)})
        rows.append(
            {
                "Language": lang,
                "Metric": "Issues Found",
                "Count": sum(pr.issue_count for pr in lang_prs),
            }
        )
    df = pd.DataFrame(rows)

    chart = (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5, size=34)
        .encode(
            x=alt.X("Language:N", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Count:Q", title="Count", axis=alt.Axis(tickMinStep=1)),
            xOffset=alt.XOffset("Metric:N"),
            color=alt.Color(
                "Metric:N",
                scale=alt.Scale(
                    domain=["Pull Requests", "Issues Found"],
                    range=[SAGE_PALETTE["dark_sage"], SAGE_PALETTE["primary"]],
                ),
                title=None,
            ),
            tooltip=["Language", "Metric", "Count"],
        )
    )
    return _style_chart(chart, height=270)


def build_severity_breakdown_chart(reviews: list[PullRequestReview]) -> alt.Chart:
    """Donut chart of High, Medium, and Low issues across reviews."""
    counts = {"High": 0, "Medium": 0, "Low": 0}
    for pr in reviews:
        for issue in pr.issues:
            counts[issue.severity] = counts.get(issue.severity, 0) + 1

    df = pd.DataFrame(
        [{"Severity": sev, "Issues": cnt} for sev, cnt in counts.items()]
    )

    chart = (
        alt.Chart(df)
        .mark_arc(innerRadius=55, outerRadius=95, cornerRadius=4)
        .encode(
            theta=alt.Theta("Issues:Q"),
            color=alt.Color(
                "Severity:N",
                scale=alt.Scale(
                    domain=["High", "Medium", "Low"],
                    range=[SAGE_PALETTE["high"], SAGE_PALETTE["medium"], SAGE_PALETTE["low"]],
                ),
                title="Severity",
            ),
            tooltip=["Severity", "Issues"],
        )
    )
    return _style_chart(chart, height=270)


def build_review_trends_chart(reviews: list[PullRequestReview]) -> alt.Chart:
    """Time-series chart showing PR reviews and issues discovered by date."""
    daily: dict[str, dict[str, int]] = {}
    for pr in reviews:
        day_key = pr.reviewed_at.strftime("%Y-%m-%d")
        bucket = daily.setdefault(day_key, {"Pull Requests": 0, "Issues Found": 0})
        bucket["Pull Requests"] += 1
        bucket["Issues Found"] += pr.issue_count

    rows = []
    for day in sorted(daily):
        rows.append({"Date": day, "Series": "Pull Requests", "Count": daily[day]["Pull Requests"]})
        rows.append({"Date": day, "Series": "Issues Found", "Count": daily[day]["Issues Found"]})

    df = pd.DataFrame(rows)
    chart = (
        alt.Chart(df)
        .mark_line(point=alt.OverlayMarkDef(size=70), strokeWidth=2.5)
        .encode(
            x=alt.X("Date:T", title="Review date"),
            y=alt.Y("Count:Q", title="Count", axis=alt.Axis(tickMinStep=1)),
            color=alt.Color(
                "Series:N",
                scale=alt.Scale(
                    domain=["Pull Requests", "Issues Found"],
                    range=[SAGE_PALETTE["dark_sage"], SAGE_PALETTE["medium"]],
                ),
                title=None,
            ),
            tooltip=[
                alt.Tooltip("Date:T", title="Date"),
                alt.Tooltip("Series:N", title="Metric"),
                alt.Tooltip("Count:Q", title="Count"),
            ],
        )
    )
    return _style_chart(chart, height=280)


def build_repository_stats_chart(reviews: list[PullRequestReview]) -> alt.Chart:
    """Horizontal stacked bar chart showing issues by severity per repository."""
    rows = []
    for pr in reviews:
        repo_short = pr.repository.split("/")[-1]
        for sev in ("High", "Medium", "Low"):
            cnt = pr.count_by_severity(sev)
            if cnt > 0:
                rows.append({"Repository": repo_short, "Severity": sev, "Issues": cnt})
        if pr.issue_count == 0:
            rows.append({"Repository": repo_short, "Severity": "Low", "Issues": 0})

    df = pd.DataFrame(rows).groupby(["Repository", "Severity"], as_index=False)["Issues"].sum()
    chart = (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, size=24)
        .encode(
            y=alt.Y("Repository:N", title=None, sort="-x"),
            x=alt.X("Issues:Q", title="Total issues", axis=alt.Axis(tickMinStep=1)),
            color=alt.Color(
                "Severity:N",
                scale=alt.Scale(
                    domain=["High", "Medium", "Low"],
                    range=[SAGE_PALETTE["high"], SAGE_PALETTE["medium"], SAGE_PALETTE["low"]],
                ),
                title="Severity",
            ),
            tooltip=["Repository", "Severity", "Issues"],
        )
    )
    return _style_chart(chart, height=280)


def build_language_severity_chart(reviews: list[PullRequestReview]) -> alt.Chart:
    """Stacked bar chart breaking down High/Medium/Low issues for Python vs C++."""
    rows = []
    for lang in ("Python", "C++"):
        lang_prs = [pr for pr in reviews if pr.language == lang]
        for sev in ("High", "Medium", "Low"):
            rows.append(
                {
                    "Language": lang,
                    "Severity": sev,
                    "Issues": sum(pr.count_by_severity(sev) for pr in lang_prs),
                }
            )
    df = pd.DataFrame(rows)

    chart = (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=48)
        .encode(
            x=alt.X("Language:N", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Issues:Q", title="Issues found", axis=alt.Axis(tickMinStep=1)),
            color=alt.Color(
                "Severity:N",
                scale=alt.Scale(
                    domain=["High", "Medium", "Low"],
                    range=[SAGE_PALETTE["high"], SAGE_PALETTE["medium"], SAGE_PALETTE["low"]],
                ),
                title="Severity",
            ),
            tooltip=["Language", "Severity", "Issues"],
        )
    )
    return _style_chart(chart, height=280)
