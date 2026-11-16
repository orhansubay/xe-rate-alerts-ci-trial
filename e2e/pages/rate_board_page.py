"""Page object for the rate board (the only page of the app).

The app has no test ids, so locators use CSS classes and text.
Methods return locators, so tests can use expect(...) and wait for the page to update.
"""

from playwright.sync_api import Locator, Page

from utils.config import BASE_URL


class RateBoardPage:
    """The "Xe Rate Board" page."""

    def __init__(self, page: Page):
        """Keep the Playwright page."""
        self.page = page

    def open(self) -> None:
        """Go to the rate board."""
        self.page.goto(BASE_URL)

    def cards(self) -> Locator:
        """All rate cards."""
        return self.page.locator(".card")

    def card(self, pair: str) -> Locator:
        """The card of one pair, for example "USD/CAD" (the page shows it as "USD / CAD")."""
        return self.cards().filter(has_text=pair.replace("/", " / "))

    def rate_for(self, pair: str) -> Locator:
        """The rate shown on the card of one pair."""
        return self.card(pair).locator(".rate")

    def last_updated(self) -> Locator:
        """The "Last updated" text in the header."""
        return self.page.locator(".updated")

    def error_message(self) -> Locator:
        """The error message for the user: an element with role "alert". The app has none today."""
        return self.page.get_by_role("alert")

    def click_refresh(self) -> None:
        """Click the "Refresh rates" button."""
        self.page.get_by_role("button", name="Refresh rates").click()
