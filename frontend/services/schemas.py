"""Typed API contract schemas for the Serverless GenAI PR Reviewer frontend.

These Pydantic models define the expected JSON payloads from a future FastAPI
backend so the Streamlit UI remains decoupled from backend implementation details.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

SupportedLanguage = Literal["Python", "C++"]
IssueSeverity = Literal["High", "Medium", "Low"]
ReviewStatus = Literal["Reviewed", "In Progress", "Pending", "Failed"]


class ReviewIssue(BaseModel):
    """Single code-review finding reported by the GenAI reviewer."""

    id: str
    file_name: str
    line_number: int = Field(ge=1)
    severity: IssueSeverity
    category: str
    title: str
    description: str
    recommendation: str


class PullRequestReview(BaseModel):
    """Pull request metadata paired with its AI-generated review output."""

    id: str
    repository: str
    pr_number: int = Field(ge=1)
    title: str
    author: str
    language: SupportedLanguage
    status: ReviewStatus
    reviewed_at: datetime
    github_url: str
    branch: str
    files_changed: int = Field(ge=0, default=0)
    summary: str
    issues: list[ReviewIssue] = Field(default_factory=list)

    @property
    def issue_count(self) -> int:
        """Return total number of issues detected in this PR."""
        return len(self.issues)

    @property
    def critical_count(self) -> int:
        """Return count of High-severity (critical) issues."""
        return sum(1 for issue in self.issues if issue.severity == "High")

    def count_by_severity(self, severity: IssueSeverity) -> int:
        """Return issue count for a specific severity level."""
        return sum(1 for issue in self.issues if issue.severity == severity)


class DashboardMetrics(BaseModel):
    """Aggregated KPI metrics displayed on the Dashboard overview."""

    total_prs: int = 0
    reviewed_prs: int = 0
    total_issues: int = 0
    critical_issues: int = 0
    python_prs: int = 0
    cpp_prs: int = 0
    python_issues: int = 0
    cpp_issues: int = 0


class BackendHealth(BaseModel):
    """Connection check payload for the FastAPI backend placeholder."""

    connected: bool
    status_label: str
    message: str
    endpoint: str
    latency_ms: float | None = None
