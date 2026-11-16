"""Rate board UI, with /api/rates mocked so the rates are known."""

import allure
from playwright.sync_api import expect

from utils.data import mocked_rates
from utils.ui_helpers import mock_rates


def test_each_pair_shows_the_rate_returned_by_the_api(page, rate_board_page):
    """Each pair shows the rate that the API returned for it, and the page shows when it was updated."""
    with allure.step("Open the rate board while the API returns known rates"):
        mock_rates(page, mocked_rates(usd_cad=1.4271, gbp_usd=1.3212, eur_usd=1.1022))
        rate_board_page.open()

    with allure.step("Each pair shows its own rate"):
        expect(rate_board_page.rate_for("USD/CAD")).to_have_text("1.4271")
        expect(rate_board_page.rate_for("GBP/USD")).to_have_text("1.3212")
        expect(rate_board_page.rate_for("EUR/USD")).to_have_text("1.1022")

    with allure.step("The page shows when it was last updated"):
        expect(rate_board_page.last_updated()).to_contain_text("Last updated")


def test_rates_are_shown_with_four_decimals(page, rate_board_page):
    """Rates are always shown with 4 decimals, for example 1.3 as 1.3000 and 2 as 2.0000."""
    mock_rates(page, mocked_rates(usd_cad=1.3, gbp_usd=1.25, eur_usd=2))

    rate_board_page.open()

    expect(rate_board_page.rate_for("USD/CAD")).to_have_text("1.3000")
    expect(rate_board_page.rate_for("GBP/USD")).to_have_text("1.2500")
    expect(rate_board_page.rate_for("EUR/USD")).to_have_text("2.0000")


def test_refresh_shows_the_new_rates(page, rate_board_page):
    """After the API returns new rates, clicking "Refresh rates" updates the cards."""
    with allure.step("Open the rate board with the first rates"):
        mock_rates(page, mocked_rates(usd_cad=1.4271, gbp_usd=1.3212, eur_usd=1.1022))
        rate_board_page.open()
        expect(rate_board_page.rate_for("USD/CAD")).to_have_text("1.4271")

    with allure.step("The API now returns different rates, and the user clicks Refresh"):
        mock_rates(page, mocked_rates(usd_cad=1.5000, gbp_usd=1.4000, eur_usd=1.2000))
        rate_board_page.click_refresh()

    with allure.step("The cards show the new rates"):
        expect(rate_board_page.rate_for("USD/CAD")).to_have_text("1.5000")
        expect(rate_board_page.rate_for("GBP/USD")).to_have_text("1.4000")
        expect(rate_board_page.rate_for("EUR/USD")).to_have_text("1.2000")
