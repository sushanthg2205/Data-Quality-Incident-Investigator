
import json
from pathlib import Path

PATTERN_PATH = Path(
    "workflows/eventbridge_event_pattern.json"
)


def load_pattern():
    with PATTERN_PATH.open(encoding="utf-8") as file:
        return json.load(file)


def event_matches_pattern(event, pattern):
    """Basic local matching for this project's EventBridge pattern."""

    for key, expected_values in pattern.items():
        if key not in event:
            return False

        if key == "detail":
            if not isinstance(event[key], dict):
                return False

            if not event_matches_pattern(
                event[key],
                expected_values,
            ):
                return False

        elif event[key] not in expected_values:
            return False

    return True


def test_eventbridge_pattern_configuration():
    pattern = load_pattern()

    assert pattern["source"] == ["data-quality.incident"]
    assert pattern["detail-type"] == [
        "Data Quality Incident Detected"
    ]


def test_eventbridge_matches_high_customer_incident():
    pattern = load_pattern()

    event = {
        "source": "data-quality.incident",
        "detail-type": "Data Quality Incident Detected",
        "detail": {
            "dataset": "customers",
            "severity": "HIGH",
        },
    }

    assert event_matches_pattern(event, pattern)


def test_eventbridge_matches_medium_order_incident():
    pattern = load_pattern()

    event = {
        "source": "data-quality.incident",
        "detail-type": "Data Quality Incident Detected",
        "detail": {
            "dataset": "orders",
            "severity": "MEDIUM",
        },
    }

    assert event_matches_pattern(event, pattern)


def test_eventbridge_rejects_low_severity_incident():
    pattern = load_pattern()

    event = {
        "source": "data-quality.incident",
        "detail-type": "Data Quality Incident Detected",
        "detail": {
            "dataset": "sales",
            "severity": "LOW",
        },
    }

    assert not event_matches_pattern(event, pattern)


def test_eventbridge_rejects_unknown_dataset():
    pattern = load_pattern()

    event = {
        "source": "data-quality.incident",
        "detail-type": "Data Quality Incident Detected",
        "detail": {
            "dataset": "employees",
            "severity": "HIGH",
        },
    }

    assert not event_matches_pattern(event, pattern)


def test_eventbridge_rejects_wrong_source():
    pattern = load_pattern()

    event = {
        "source": "unknown.application",
        "detail-type": "Data Quality Incident Detected",
        "detail": {
            "dataset": "customers",
            "severity": "HIGH",
        },
    }

    assert not event_matches_pattern(event, pattern)
