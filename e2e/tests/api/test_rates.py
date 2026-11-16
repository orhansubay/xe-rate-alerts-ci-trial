"""Rates API: GET /api/rates.

The backend gets live rates from Xe, so these tests never check an exact rate.
They check the structure and rules that are always true.
"""

from datetime import datetime

import pytest

# Both tests call the real Xe API. Run without them with: pytest -m "not live"
pytestmark = pytest.mark.live

EXPECTED_PAIRS = {"USD/CAD", "GBP/USD", "EUR/USD"}


def test_rates_response_has_the_three_pairs(api):
    """GET /api/rates returns 200 with one entry for each of the three pairs, with pair, rate and asOf."""
    response = api.get_rates()

    assert response.status == 200
    rates = response.json()
    assert {item["pair"] for item in rates} == EXPECTED_PAIRS
    assert len(rates) == len(EXPECTED_PAIRS)
    for item in rates:
        assert {"pair", "rate", "asOf"} <= set(item), f"{item} is missing a field"


def test_rates_follow_the_rules_that_are_always_true(api):
    """Each rate is a positive number with at most 4 decimals, and asOf is a valid date."""
    rates = api.get_rates().json()

    for item in rates:
        pair, rate, as_of = item["pair"], item["rate"], item["asOf"]
        assert isinstance(rate, (int, float)), f"{pair}: rate is not a number"
        assert rate > 0, f"{pair}: rate is not positive"
        assert round(rate, 4) == rate, f"{pair}: rate has more than 4 decimals"
        datetime.fromisoformat(as_of.replace("Z", "+00:00"))  # raises an error if it is not a date
