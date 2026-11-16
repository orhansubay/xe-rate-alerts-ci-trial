"""Helpers for UI tests."""

from playwright.sync_api import Page


def mock_rates(page: Page, rates: list[dict]) -> None:
    """Make GET /api/rates return the given rates, without calling the backend.

    If called again, the new rates replace the earlier ones.
    """
    page.route("**/api/rates", lambda route: route.fulfill(json=rates))


def mock_rates_server_error(page: Page) -> None:
    """Make GET /api/rates fail with a 500 error and a plain text body, like the backend does."""
    page.route(
        "**/api/rates",
        lambda route: route.fulfill(status=500, content_type="text/plain", body="Internal Server Error"),
    )


def mock_rates_network_failure(page: Page) -> None:
    """Make GET /api/rates fail at network level, as if the connection was lost."""
    page.route("**/api/rates", lambda route: route.abort())
