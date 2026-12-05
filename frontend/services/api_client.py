"""Clean FastAPI integration client and data-source orchestration.

This module prepares the HTTP integration boundary for a future FastAPI backend
without embedding any backend logic, database access, or AI inference inside
the Streamlit frontend.
"""

from __future__ import annotations

import os
import time
from typing import Literal

import requests
import streamlit as st

from services.sample_data import get_sample_preview_reviews
from services.schemas import BackendHealth, DashboardMetrics, PullRequestReview

DataSourceMode = Literal["sample_preview", "live_backend", "empty_preview"]

DEFAULT_BACKEND_URL = os.getenv("PR_REVIEWER_API_URL", "http://localhost:8000")


class BackendAPIClient:
    """HTTP client structured for future FastAPI backend endpoints."""

    def __init__(self, base_url: str = DEFAULT_BACKEND_URL, timeout: float = 4.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def check_health(self) -> BackendHealth:
        """Probe the configured FastAPI `/health` endpoint."""
        endpoint = f"{self.base_url}/health"
        start = time.perf_counter()
        try:
            response = requests.get(endpoint, timeout=self.timeout)
            elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
            if response.ok:
                return BackendHealth(
                    connected=True,
                    status_label="Connected",
                    message="FastAPI backend responded with HTTP 200 OK.",
                    endpoint=endpoint,
                    latency_ms=elapsed_ms,
                )
            return BackendHealth(
                connected=False,
                status_label="Unhealthy",
                message=f"Backend returned HTTP {response.status_code}.",
                endpoint=endpoint,
                latency_ms=elapsed_ms,
            )
        except requests.RequestException:
            return BackendHealth(
                connected=False,
                status_label="Not Connected (Placeholder)",
                message=(
                    "No active FastAPI backend detected at this URL. "
                    "Use Sample UI Preview mode or start your FastAPI server later."
                ),
                endpoint=endpoint,
                latency_ms=None,
            )

    def fetch_pull_requests(self) -> list[PullRequestReview]:
        """Fetch pull request reviews from `GET /api/v1/pull-requests`."""
        endpoint = f"{self.base_url}/api/v1/pull-requests"
        response = requests.get(endpoint, timeout=self.timeout)
        response.raise_for_status()
        payload = response.json()
        items = payload.get("items", payload) if isinstance(payload, dict) else payload
        return [PullRequestReview.model_validate(item) for item in items]

    def fetch_review_detail(self, pr_id: str) -> PullRequestReview | None:
        """Fetch a single PR review from `GET /api/v1/pull-requests/{pr_id}`."""
        endpoint = f"{self.base_url}/api/v1/pull-requests/{pr_id}"
        response = requests.get(endpoint, timeout=self.timeout)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return PullRequestReview.model_validate(response.json())


@st.cache_data(ttl=30, show_spinner=False)
def _cached_live_fetch(base_url: str) -> tuple[list[dict], str | None]:
    """Fetch and cache serialized PR payloads from FastAPI for 30 seconds."""
    client = BackendAPIClient(base_url=base_url)
    try:
        reviews = client.fetch_pull_requests()
        return [review.model_dump(mode="json") for review in reviews], None
    except requests.RequestException as exc:
        return [], f"Unable to reach FastAPI backend at `{base_url}` ({type(exc).__name__})."
    except ValueError as exc:
        return [], f"Invalid response format from backend: {exc}"


def load_reviews(
    mode: DataSourceMode,
    backend_url: str,
) -> tuple[list[PullRequestReview], bool, str | None]:
    """Return `(reviews, is_sample_preview, error_message)` for the active mode."""
    if mode == "empty_preview":
        return [], False, None

    if mode == "sample_preview":
        return get_sample_preview_reviews(), True, None

    raw_items, error_message = _cached_live_fetch(backend_url)
    if error_message:
        return [], False, error_message
    return [PullRequestReview.model_validate(item) for item in raw_items], False, None


def compute_dashboard_metrics(reviews: list[PullRequestReview]) -> DashboardMetrics:
    """Aggregate KPI counts from a list of PullRequestReview items."""
    reviewed_prs = sum(1 for pr in reviews if pr.status == "Reviewed")
    total_issues = sum(pr.issue_count for pr in reviews)
    critical_issues = sum(pr.critical_count for pr in reviews)
    python_prs = sum(1 for pr in reviews if pr.language == "Python")
    cpp_prs = sum(1 for pr in reviews if pr.language == "C++")
    python_issues = sum(pr.issue_count for pr in reviews if pr.language == "Python")
    cpp_issues = sum(pr.issue_count for pr in reviews if pr.language == "C++")

    return DashboardMetrics(
        total_prs=len(reviews),
        reviewed_prs=reviewed_prs,
        total_issues=total_issues,
        critical_issues=critical_issues,
        python_prs=python_prs,
        cpp_prs=cpp_prs,
        python_issues=python_issues,
        cpp_issues=cpp_issues,
    )
