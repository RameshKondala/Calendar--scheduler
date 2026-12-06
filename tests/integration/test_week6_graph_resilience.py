"""Week 6 characterization tests for Microsoft Graph resilience."""

from unittest.mock import patch

import requests

from app import create_app
from app.gateways.graph_outlook import GraphOutlookGateway
from config import TestingConfig


class MockGraphResponse:
    def __init__(self, status_code, body=None, headers=None):
        self.status_code = status_code
        self.body = body or {}
        self.headers = headers or {}

    def json(self):
        return self.body

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(
                f"Graph returned HTTP {self.status_code}"
            )


def make_client():
    gateway = GraphOutlookGateway(
        calendar_id="week6-test-calendar",
        access_token_provider=lambda: "fake-test-token",
        timeout_seconds=8,
    )
    app = create_app(
        config_object=TestingConfig,
        outlook_gateway=gateway,
    )
    return app.test_client()


def test_graph_429_with_retry_after_returns_503_without_retry():
    """Document current handling of Microsoft Graph throttling."""

    client = make_client()

    with patch(
        "app.gateways.graph_outlook.requests.request",
        return_value=MockGraphResponse(
            429,
            {"error": {"code": "TooManyRequests"}},
            {"Retry-After": "10"},
        ),
    ) as mocked_request:

        response = client.post(
            "/api/v1/availability",
            json={
                "appointment_type": "initial_fitting",
                "date_start": "2026-09-29",
                "date_end": "2026-09-29",
            },
        )

    assert response.status_code == 503
    error = response.get_json()["error"]
    assert error["code"] == "OUTLOOK_UNAVAILABLE"
    assert error["retryable"] is True

    # Current gateway makes no automatic retry.
    assert mocked_request.call_count == 1


def test_graph_post_timeout_returns_503_without_reposting():
    """Document the ambiguous outcome of an event-creation timeout."""

    client = make_client()
    calls = []

    def fake_graph_request(method, url, **kwargs):
        calls.append({"method": method, "url": url})

        if method == "GET":
            # Availability checks find an empty calendar.
            return MockGraphResponse(200, {"value": []})

        if method == "POST":
            # The client does not know whether Graph created the event.
            raise requests.Timeout("Simulated Graph POST timeout")

        raise AssertionError(f"Unexpected HTTP method: {method}")

    with patch(
        "app.gateways.graph_outlook.requests.request",
        side_effect=fake_graph_request,
    ):
        response = client.post(
            "/api/v1/appointments",
            json={
                "customer": {
                    "name": "Week 6 Test",
                    "email": "test@example.com",
                },
                "appointment_type_id": 1,
                "start": "2026-09-29T09:00:00",
                "confirmation": True,
            },
        )

    assert response.status_code == 503

    error = response.get_json()["error"]
    assert error["code"] == "OUTLOOK_UNAVAILABLE"
    assert error["retryable"] is True

    # An automatic second POST could create a duplicate appointment.
    post_calls = [
        call for call in calls if call["method"] == "POST"
    ]
    assert len(post_calls) == 1
