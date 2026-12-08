
import importlib
import json

lambda_module = importlib.import_module(
    "infrastructure.lambda.handler"
)

lambda_handler = lambda_module.lambda_handler


def sample_incident():
    return {
        "dataset": "customers",
        "rule_id": "CUSTOMER_MISSING_EMAIL",
        "severity": "MEDIUM",
        "row_number": 5,
        "record_id": "CUST0004",
        "column": "email",
        "description": "Missing value in email",
        "observed_value": None,
    }


def test_lambda_direct_event():
    result = lambda_handler(sample_incident())

    body = json.loads(result["body"])

    assert result["statusCode"] == 200
    assert body["status"] == "SUCCESS"
    assert body["investigation"]["priority"] == "MEDIUM"
    assert body["investigation"]["investigation_status"] == "INVESTIGATED"


def test_lambda_api_gateway_event():
    event = {
        "body": json.dumps(sample_incident())
    }

    result = lambda_handler(event)

    body = json.loads(result["body"])

    assert result["statusCode"] == 200
    assert body["status"] == "SUCCESS"


def test_lambda_missing_required_field():
    event = {
        "dataset": "customers",
        "description": "Missing email",
    }

    result = lambda_handler(event)

    body = json.loads(result["body"])

    assert result["statusCode"] == 400
    assert body["status"] == "ERROR"
    assert "rule_id" in body["message"]


def test_lambda_invalid_json():
    event = {
        "body": "{invalid-json}"
    }

    result = lambda_handler(event)

    body = json.loads(result["body"])

    assert result["statusCode"] == 400
    assert body["status"] == "ERROR"
