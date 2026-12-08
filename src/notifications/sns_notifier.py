
import json
import os

import boto3
from botocore.exceptions import (
    BotoCoreError,
    ClientError,
)


class SNSNotifier:
    def __init__(self):
        self.provider = os.getenv(
            "NOTIFICATION_PROVIDER",
            "local",
        ).strip().lower()

        self.region = (
            os.getenv("AWS_REGION", "").strip()
            or "ap-south-1"
        )

        self.topic_arn = os.getenv(
            "SNS_TOPIC_ARN",
            "",
        ).strip()

        self.client = None

        if self.provider == "sns":
            if not self.topic_arn:
                raise ValueError(
                    "SNS_TOPIC_ARN is required for SNS mode."
                )

            aws_profile = os.getenv("AWS_PROFILE", "").strip()

            if aws_profile:
                session = boto3.Session(
                    profile_name=aws_profile,
                    region_name=self.region,
                )
            else:
                os.environ.pop("AWS_PROFILE", None)

                session = boto3.Session(
                    region_name=self.region,
                )
            self.client = session.client("sns")
        elif self.provider != "local":
            raise ValueError(
                f"Unsupported notification provider: {self.provider}"
            )

    def send_incident_notification(self, incident):
        required_fields = [
            "dataset",
            "rule_id",
            "severity",
            "description",
        ]

        missing_fields = [
            field
            for field in required_fields
            if not incident.get(field)
        ]

        if missing_fields:
            raise ValueError(
                f"Missing incident fields: {missing_fields}"
            )

        subject = (
            f"Data Quality Incident: "
            f"{incident['severity']} - "
            f"{incident['dataset']}"
        )

        message = {
            "message": "A data quality incident was detected.",
            "dataset": incident["dataset"],
            "rule_id": incident["rule_id"],
            "severity": incident["severity"],
            "description": incident["description"],
            "record_id": incident.get("record_id"),
            "recommendation": incident.get(
                "recommendation",
                "Investigate the affected record.",
            ),
        }

        message_text = json.dumps(
            message,
            indent=2,
        )

        if self.provider == "local":
            print("\nLOCAL INCIDENT NOTIFICATION")
            print("=" * 50)
            print("SUBJECT:", subject)
            print(message_text)
            print("=" * 50)

            return {
                "status": "SUCCESS",
                "provider": "local",
                "subject": subject,
                "message": message,
            }

        try:
            response = self.client.publish(
                TopicArn=self.topic_arn,
                Subject=subject[:100],
                Message=message_text,
            )

            return {
                "status": "SUCCESS",
                "provider": "sns",
                "message_id": response["MessageId"],
            }

        except (ClientError, BotoCoreError) as error:
            raise RuntimeError(
                f"SNS notification failed: {error}"
            ) from error
