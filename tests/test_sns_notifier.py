
import pytest
from src.notifications.sns_notifier import SNSNotifier


@pytest.fixture
def sample_incident():
    return {
        "dataset": "customers",
        "rule_id": "CUSTOMER_MISSING_EMAIL",
        "severity": "HIGH",
        "description": "Missing value in email",
        "record_id": "CUST0004",
        "recommendation": "Request the missing customer email.",
    }


def test_local_notification_success(
    monkeypatch,
    sample_incident,
    capsys,
):
    monkeypatch.setenv("NOTIFICATION_PROVIDER", "local")

    notifier = SNSNotifier()
    result = notifier.send_incident_notification(
        sample_incident
    )

    assert result["status"] == "SUCCESS"
    assert result["provider"] == "local"
    assert result["message"]["dataset"] == "customers"

    output = capsys.readouterr().out
    assert "LOCAL INCIDENT NOTIFICATION" in output
    assert "CUSTOMER_MISSING_EMAIL" in output


def test_notification_rejects_missing_fields(
    monkeypatch,
):
    monkeypatch.setenv("NOTIFICATION_PROVIDER", "local")

    notifier = SNSNotifier()

    with pytest.raises(ValueError, match="Missing incident fields"):
        notifier.send_incident_notification({
            "dataset": "customers",
            "severity": "HIGH",
        })


def test_notification_rejects_unsupported_provider(
    monkeypatch,
):
    monkeypatch.setenv(
        "NOTIFICATION_PROVIDER",
        "unsupported",
    )

    with pytest.raises(
        ValueError,
        match="Unsupported notification provider",
    ):
        SNSNotifier()


def test_sns_mode_requires_topic_arn(
    monkeypatch,
):
    monkeypatch.setenv("NOTIFICATION_PROVIDER", "sns")
    monkeypatch.delenv("SNS_TOPIC_ARN", raising=False)

    with pytest.raises(
        ValueError,
        match="SNS_TOPIC_ARN is required",
    ):
        SNSNotifier()


def test_sns_notification_uses_publish(
    monkeypatch,
    sample_incident,
):
    monkeypatch.setenv("NOTIFICATION_PROVIDER", "sns")
    monkeypatch.setenv(
        "SNS_TOPIC_ARN",
        "arn:aws:sns:ap-south-1:123456789012:test-topic",
    )

    class MockSNSClient:
        def publish(self, **kwargs):
            assert kwargs["TopicArn"].endswith("test-topic")
            assert "CUSTOMER_MISSING_EMAIL" in kwargs["Message"]

            return {
                "MessageId": "mock-message-123"
            }

    notifier = SNSNotifier()
    notifier.client = MockSNSClient()

    result = notifier.send_incident_notification(
        sample_incident
    )

    assert result["status"] == "SUCCESS"
    assert result["provider"] == "sns"
    assert result["message_id"] == "mock-message-123"
