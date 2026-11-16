"""Fixtures for UI tests."""

import pytest

from pages.rate_board_page import RateBoardPage


@pytest.fixture
def rate_board_page(page) -> RateBoardPage:
    """The rate board page object, using the Playwright page of the test."""
    return RateBoardPage(page)
