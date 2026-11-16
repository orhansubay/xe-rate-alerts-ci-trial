"""Alerts API: known defects (see NOTES.md).

Each test checks the CORRECT behaviour and is marked xfail, because it fails today.
With strict=True, a test fails once its defect is fixed, so the mark must be removed.
"""

import pytest

from utils.data import valid_alert


@pytest.mark.xfail(strict=True, reason="A-1: a negative threshold is accepted with 201")
def test_negative_threshold_is_rejected(api):
    """A-1: a negative threshold is rejected with 400 and no alert is saved, because a rate is never negative."""
    alerts_before = api.list_alerts().json()

    response = api.create_alert(valid_alert(threshold=-5))

    assert response.status == 400
    assert api.list_alerts().json() == alerts_before


@pytest.mark.xfail(strict=True, reason="A-2: a missing threshold is accepted and saved as 0")
def test_missing_threshold_is_rejected(api):
    """A-2: a request without a threshold is rejected with 400 and no alert is saved."""
    alerts_before = api.list_alerts().json()

    response = api.create_alert({"pair": "USD/CAD", "direction": "above"})

    assert response.status == 400
    assert api.list_alerts().json() == alerts_before


@pytest.mark.xfail(strict=True, reason="A-3: the Location header points to /api/alerts, not to the new alert")
def test_created_alert_location_points_to_the_alert(api):
    """A-3: the Location header of a 201 response ends with /api/alerts/{id} of the new alert."""
    response = api.create_alert(valid_alert())

    assert response.status == 201
    alert_id = response.json()["id"]
    assert response.headers["location"].endswith(f"/api/alerts/{alert_id}")
