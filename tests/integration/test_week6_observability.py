"""Week 6 integration tests for error logging and request correlation."""

import logging

from flask import Flask

from app.errors.handlers import (
    OutlookUnavailableError,
    register_error_handlers,
)


def test_unexpected_exception_logs_request_id_and_hides_details(caplog):
    """Unexpected exceptions must be logged without exposing internals."""

    probe_app = Flask(__name__)
    register_error_handlers(probe_app)

    @probe_app.get("/boom-observability")
    def boom_observability():
        raise RuntimeError("sensitive internal database detail")

    with caplog.at_level(logging.ERROR):
        response = probe_app.test_client().get(
            "/boom-observability",
            headers={"X-Request-Id": "week6-observability-001"},
        )

    assert response.status_code == 500

    error = response.get_json()["error"]
    assert error["code"] == "INTERNAL_ERROR"
    assert error["request_id"] == "week6-observability-001"
    assert "sensitive internal database detail" not in error["message"]

    matching_records = [
        record
        for record in caplog.records
        if record.getMessage() == "Unhandled exception"
    ]

    assert matching_records
    assert matching_records[0].request_id == "week6-observability-001"
    assert matching_records[0].exc_info is not None


def test_app_error_preserves_request_id_in_response_and_logs(caplog):
    """Handled Graph failures must preserve their request ID."""

    probe_app = Flask(__name__)
    register_error_handlers(probe_app)

    @probe_app.get("/outlook-failure-observability")
    def outlook_failure_observability():
        raise OutlookUnavailableError()

    with caplog.at_level(logging.ERROR):
        response = probe_app.test_client().get(
            "/outlook-failure-observability",
            headers={"X-Request-Id": "week6-graph-503-001"},
        )

    assert response.status_code == 503

    error = response.get_json()["error"]
    assert error["code"] == "OUTLOOK_UNAVAILABLE"
    assert error["retryable"] is True
    assert error["request_id"] == "week6-graph-503-001"

    matching_records = [
        record
        for record in caplog.records
        if "Unhandled AppError OUTLOOK_UNAVAILABLE" in record.getMessage()
    ]

    assert matching_records
    assert matching_records[0].request_id == "week6-graph-503-001"
