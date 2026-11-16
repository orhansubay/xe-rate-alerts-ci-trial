"""Rate board UI: what the user sees when loading or refreshing the rates fails.

Each test checks the CORRECT behaviour (the user sees an error message) and is marked xfail,
because the app shows nothing today. With strict=True, a test fails once its defect is fixed,
so the mark must be removed. The error message is an element with role "alert".
"""

import allure
import pytest
from playwright.sync_api import expect

from utils.data import mocked_rates
from utils.ui_helpers import mock_rates, mock_rates_network_failure, mock_rates_server_error


@pytest.mark.xfail(strict=True, reason="UI-1: a failed refresh shows no message, the old rates stay")
def test_refresh_with_a_network_error_shows_an_error_message(page, rate_board_page):
    """UI-1: if the connection is lost during a refresh, the user sees an error message."""
    with allure.step("Open the rate board with known rates"):
        mock_rates(page, mocked_rates(usd_cad=1.4271))
        rate_board_page.open()
        expect(rate_board_page.rate_for("USD/CAD")).to_have_text("1.4271")

    with allure.step("The connection is lost and the user clicks Refresh"):
        mock_rates_network_failure(page)
        rate_board_page.click_refresh()

    with allure.step("The page shows an error message"):
        expect(rate_board_page.error_message()).to_be_visible()


@pytest.mark.xfail(strict=True, reason="UI-1: a failed refresh shows no message, the old rates stay")
def test_refresh_with_a_server_error_shows_an_error_message(page, rate_board_page):
    """UI-1: if the backend returns 500 during a refresh, the user sees an error message."""
    with allure.step("Open the rate board with known rates"):
        mock_rates(page, mocked_rates(usd_cad=1.4271))
        rate_board_page.open()
        expect(rate_board_page.rate_for("USD/CAD")).to_have_text("1.4271")

    with allure.step("The backend returns 500 and the user clicks Refresh"):
        mock_rates_server_error(page)
        rate_board_page.click_refresh()

    with allure.step("The page shows an error message"):
        expect(rate_board_page.error_message()).to_be_visible()


@pytest.mark.xfail(strict=True, reason="UI-3: if the first load fails, the cards stay on '...' with no message")
def test_failed_first_load_shows_an_error_message(page, rate_board_page):
    """UI-3: if the rates cannot be loaded when the page opens, the user sees an error message."""
    with allure.step("Open the rate board while the backend returns 500"):
        mock_rates_server_error(page)
        rate_board_page.open()

    with allure.step("The page shows an error message"):
        expect(rate_board_page.error_message()).to_be_visible()
