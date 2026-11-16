"""Small wrapper around the backend API.

It only sends requests and returns the raw response, so tests can check
status codes, headers and bodies themselves (including error cases).
"""

from playwright.sync_api import APIRequestContext, APIResponse


class ApiClient:
    """Methods for the alerts and rates endpoints of the backend."""

    def __init__(self, request: APIRequestContext):
        """Keep the Playwright request context and a list of alerts created by tests."""
        self.request = request
        self.created_ids: list[str] = []  # alerts created by tests, removed after each test

    def list_alerts(self) -> APIResponse:
        """GET /api/alerts: return all alerts."""
        return self.request.get("/api/alerts")

    def create_alert(self, payload: dict) -> APIResponse:
        """POST /api/alerts: create an alert from the given payload.

        If the alert is created (201), its id is saved so it can be deleted after the test.
        """
        response = self.request.post("/api/alerts", data=payload)
        if response.status == 201:
            self.created_ids.append(response.json()["id"])
        return response

    def create_alert_raw(self, body: str) -> APIResponse:
        """POST /api/alerts with a raw text body, to test bodies that are not valid JSON objects."""
        return self.request.post(
            "/api/alerts", data=body, headers={"Content-Type": "application/json"}
        )

    def delete_alert(self, alert_id: str) -> APIResponse:
        """DELETE /api/alerts/{id}: delete one alert."""
        return self.request.delete(f"/api/alerts/{alert_id}")

    def get_rates(self) -> APIResponse:
        """GET /api/rates: return the current rates for the three pairs."""
        return self.request.get("/api/rates")
