
import json
import logging
from datetime import UTC, datetime

from src.investigation.incident_investigator import investigate_incident

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context=None):
    """
    AWS Lambda entry point for investigating a data-quality incident.

    Accepts either:
    1. A direct incident dictionary.
    2. An API Gateway event containing a JSON body.
    """

    try:
        if not isinstance(event, dict):
            raise ValueError("Event must be a JSON object.")

        # Support API Gateway requests and direct Lambda events.
        if "body" in event:
            body = event["body"]

            if isinstance(body, str):
                incident = json.loads(body)
            elif isinstance(body, dict):
                incident = body
            else:
                raise ValueError("Event body must contain a JSON object.")
        else:
            incident = event

        if not isinstance(incident, dict):
            raise ValueError("Incident must be a JSON object.")

        required_fields = [
            "dataset",
            "rule_id",
            "description",
]

        missing_fields = [
            field
            for field in required_fields
            if not incident.get(field)
        ]

        if missing_fields:
            raise ValueError(
                f"Missing required fields: {missing_fields}"
            )

        logger.info(
            "Investigating incident: %s",
            incident.get("rule"),
        )

        result = investigate_incident(incident)

        response = {
            "status": "SUCCESS",
            "message": "Incident investigation completed.",
            "timestamp": datetime.now(UTC).isoformat(),
            "investigation": result,
        }

        logger.info("Incident investigation completed.")

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
            },
            "body": json.dumps(response, default=str),
        }

    except (ValueError, json.JSONDecodeError) as error:
        logger.warning("Invalid incident event: %s", error)

        return {
            "statusCode": 400,
            "headers": {
                "Content-Type": "application/json",
            },
            "body": json.dumps({
                "status": "ERROR",
                "message": str(error),
            }),
        }

    except Exception:
        logger.exception("Incident investigation failed.")

        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json",
            },
            "body": json.dumps({
                "status": "ERROR",
                "message": "Internal investigation error.",
            }),
        }
