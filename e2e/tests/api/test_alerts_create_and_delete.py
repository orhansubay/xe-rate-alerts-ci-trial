"""Alerts API: create, list and delete."""

import allure

from utils.data import valid_alert

UNKNOWN_ID = "00000000-0000-0000-0000-000000000000"


def test_created_alert_is_returned_and_listed(api):
    """Creating a valid alert returns 201 with the alert data, and the alert shows up in the list."""
    payload = valid_alert(pair="GBP/USD", threshold=1.25, direction="below")

    with allure.step("Create an alert"):
        response = api.create_alert(payload)

    with allure.step("The response describes the new alert"):
        assert response.status == 201
        alert = response.json()
        assert alert["id"]
        assert alert["pair"] == "GBP/USD"
        assert alert["threshold"] == 1.25
        assert alert["direction"] == "below"
        assert isinstance(alert["triggered"], bool)

    with allure.step("The alert appears in the list, unchanged"):
        listed = api.list_alerts().json()
        assert alert in listed


def test_deleted_alert_is_removed_from_the_list(api):
    """Deleting an existing alert returns 204, and the alert is no longer in the list."""
    with allure.step("Create an alert"):
        alert_id = api.create_alert(valid_alert()).json()["id"]

    with allure.step("Delete the alert"):
        response = api.delete_alert(alert_id)
        assert response.status == 204

    with allure.step("The alert is no longer in the list"):
        listed_ids = [alert["id"] for alert in api.list_alerts().json()]
        assert alert_id not in listed_ids


def test_deleting_an_unknown_alert_returns_404(api):
    """Deleting an id that does not exist returns 404."""
    response = api.delete_alert(UNKNOWN_ID)

    assert response.status == 404
