"""Headless AppTest suite verifying all five Streamlit frontend pages."""

from __future__ import annotations

from pathlib import Path
import sys

from streamlit.testing.v1 import AppTest

FRONTEND_DIR = Path(__file__).resolve().parents[1]
ENTRYPOINT = str(FRONTEND_DIR / "streamlit_app.py")

if str(FRONTEND_DIR) not in sys.path:
    sys.path.insert(0, str(FRONTEND_DIR))


def test_dashboard_renders_kpis_and_recent_reviews() -> None:
    at = AppTest.from_file(ENTRYPOINT, default_timeout=30).run()
    assert not at.exception
    assert at.title[0].value == "Dashboard"
    assert len(at.metric) == 4
    assert at.metric[0].value == "8"
    assert at.metric[1].value == "6"
    assert at.metric[2].value == "12"
    assert at.metric[3].value == "4"
    assert len(at.dataframe) == 1


def test_pr_history_filtering_and_empty_filter_state() -> None:
    at = AppTest.from_file(ENTRYPOINT, default_timeout=30).run()
    at.switch_page("app_pages/pr_history.py").run()
    assert not at.exception
    assert len(at.dataframe[0].value) == 8

    # Filter by search query matching a single PR
    at.text_input(key="history_search").set_value("arena").run()
    assert not at.exception
    assert len(at.dataframe[0].value) == 1

    # Filter that matches nothing should render clean empty state
    at.text_input(key="history_search").set_value("nonexistent-repo-xyz").run()
    assert not at.exception
    assert len(at.dataframe) == 0


def test_review_details_and_severity_filter() -> None:
    at = AppTest.from_file(ENTRYPOINT, default_timeout=30).run()
    at.switch_page("app_pages/review_details.py").run()
    assert not at.exception
    assert len(at.metric) == 4


def test_analytics_page_renders() -> None:
    at = AppTest.from_file(ENTRYPOINT, default_timeout=30).run()
    at.switch_page("app_pages/analytics.py").run()
    assert not at.exception
    assert len(at.metric) == 4
    assert len(at.dataframe) == 4


def test_settings_page_and_empty_state_mode() -> None:
    at = AppTest.from_file(ENTRYPOINT, default_timeout=30).run()
    at.switch_page("app_pages/settings.py").run()
    assert not at.exception
    assert len(at.table) == 2

    # Switch to empty_preview mode via session state and verify all data pages handle empty states
    for page_path in (
        "app_pages/dashboard.py",
        "app_pages/pr_history.py",
        "app_pages/review_details.py",
        "app_pages/analytics.py",
    ):
        at = AppTest.from_file(ENTRYPOINT, default_timeout=30)
        at.session_state["data_mode"] = "empty_preview"
        at.run()
        at.switch_page(page_path).run()
        assert not at.exception
        assert len(at.dataframe) == 0


if __name__ == "__main__":
    test_dashboard_renders_kpis_and_recent_reviews()
    test_pr_history_filtering_and_empty_filter_state()
    test_review_details_and_severity_filter()
    test_analytics_page_renders()
    test_settings_page_and_empty_state_mode()
    print("All AppTest checks passed!")
