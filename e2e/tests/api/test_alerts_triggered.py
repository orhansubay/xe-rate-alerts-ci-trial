"""Alerts API: the "triggered" flag.

The backend compares alerts with fixed stub rates, not with live rates.
The USD/CAD stub rate is 1.3650 (see utils/data.py).
"""

from utils.data import STUB_RATES, valid_alert


def test_above_alert_is_triggered_when_rate_is_higher(api):
    """USD/CAD "above 1.30" is triggered, because the stub rate (1.3650) is higher than 1.30."""
    response = api.create_alert(valid_alert(pair="USD/CAD", threshold=1.30, direction="above"))

    assert response.status == 201
    assert response.json()["triggered"] is True


def test_below_alert_is_not_triggered_when_rate_is_higher(api):
    """USD/CAD "below 1.30" is not triggered, because the stub rate (1.3650) is not lower than 1.30."""
    response = api.create_alert(valid_alert(pair="USD/CAD", threshold=1.30, direction="below"))

    assert response.status == 201
    assert response.json()["triggered"] is False


def test_above_alert_is_not_triggered_when_threshold_equals_rate(api):
    """USD/CAD "above" the stub rate itself is not triggered.

    This records the current behaviour (the backend compares with ">").
    It is unclear if "equal" should trigger, so this is a question, not a defect (A-4).
    """
    threshold = STUB_RATES["USD/CAD"]

    response = api.create_alert(valid_alert(pair="USD/CAD", threshold=threshold, direction="above"))

    assert response.status == 201
    assert response.json()["triggered"] is False
