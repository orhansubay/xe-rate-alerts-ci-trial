"""Alerts API: invalid requests are rejected and nothing is saved."""

from utils.data import valid_alert


def test_lowercase_pair_is_rejected(api):
    """A pair in lowercase ("usd/cad") is rejected with 400, and no alert is saved."""
    alerts_before = api.list_alerts().json()

    response = api.create_alert(valid_alert(pair="usd/cad"))

    assert response.status == 400
    assert "usd/cad" in response.json()["error"]
    assert api.list_alerts().json() == alerts_before


def test_unknown_direction_is_rejected(api):
    """A direction other than "above" or "below" is rejected with 400, and no alert is saved."""
    alerts_before = api.list_alerts().json()

    response = api.create_alert(valid_alert(direction="sideways"))

    assert response.status == 400
    assert "Direction" in response.json()["error"]
    assert api.list_alerts().json() == alerts_before


def test_missing_pair_is_rejected(api):
    """A request without a pair is rejected with 400, and no alert is saved."""
    alerts_before = api.list_alerts().json()

    response = api.create_alert({"threshold": 1.30, "direction": "above"})

    assert response.status == 400
    assert "Pair" in response.json()["errors"]
    assert api.list_alerts().json() == alerts_before


def test_threshold_that_is_not_a_number_is_rejected(api):
    """A threshold that is text ("abc") is rejected with 400, and no alert is saved."""
    alerts_before = api.list_alerts().json()

    response = api.create_alert(valid_alert(threshold="abc"))

    assert response.status == 400
    assert api.list_alerts().json() == alerts_before


def test_empty_body_is_rejected(api):
    """A request with an empty body is rejected with 400, and no alert is saved."""
    alerts_before = api.list_alerts().json()

    response = api.create_alert_raw("")

    assert response.status == 400
    assert api.list_alerts().json() == alerts_before
