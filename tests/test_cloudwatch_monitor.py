
import json

import pytest
from src.aws.cloudwatch_monitor import CloudWatchMonitor


@pytest.fixture
def monitor(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MONITORING_PROVIDER", "local")

    return CloudWatchMonitor()


def test_record_event_creates_jsonl_log(monitor):
    event = monitor.record_event(
        event_type="TEST_EVENT",
        status="SUCCESS",
        details={"message": "Monitoring test"},
    )

    assert event["event_type"] == "TEST_EVENT"
    assert event["status"] == "SUCCESS"

    log_path = monitor.log_file
    assert log_path.exists()

    with log_path.open(encoding="utf-8") as file:
        saved_event = json.loads(file.readline())

    assert saved_event["event_type"] == "TEST_EVENT"
    assert saved_event["details"]["message"] == "Monitoring test"


def test_record_investigation(monitor):
    event = monitor.record_investigation(
        dataset="customers",
        record_id="CUST0001",
        priority="HIGH",
        investigation_method="RULE_BASED",
    )

    assert event["event_type"] == "INCIDENT_INVESTIGATION"
    assert event["status"] == "COMPLETED"
    assert event["severity"] == "HIGH"
    assert event["details"]["record_id"] == "CUST0001"


def test_record_notification_success(monitor):
    event = monitor.record_notification(
        dataset="orders",
        record_id="ORD0001",
        status="SUCCESS",
        provider="local",
    )

    assert event["event_type"] == "INCIDENT_NOTIFICATION"
    assert event["status"] == "SUCCESS"
    assert event["severity"] == "INFO"


def test_record_notification_failure(monitor):
    event = monitor.record_notification(
        dataset="sales",
        record_id="TXN0001",
        status="FAILED",
        provider="sns",
    )

    assert event["status"] == "FAILED"
    assert event["severity"] == "ERROR"


def test_unsupported_monitoring_provider(monkeypatch):
    monkeypatch.setenv(
        "MONITORING_PROVIDER",
        "unsupported",
    )

    with pytest.raises(
        ValueError,
        match="MONITORING_PROVIDER",
    ):
        CloudWatchMonitor()
