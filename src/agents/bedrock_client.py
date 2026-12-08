
import json
import logging
import os

import boto3
from botocore.exceptions import (
    BotoCoreError,
    ClientError,
    NoCredentialsError,
)

logger = logging.getLogger(__name__)


class BedrockClient:
    """Client for invoking foundation models through Amazon Bedrock."""

    def __init__(self):
        self.region = os.getenv("AWS_REGION", "ap-south-1")
        self.model_id = os.getenv("BEDROCK_MODEL_ID", "").strip()
        self.client = None

        if not self.model_id:
            raise ValueError(
                "BEDROCK_MODEL_ID is missing from the environment."
            )

        profile = os.getenv("AWS_PROFILE", "").strip()

        try:
            if profile:
                session = boto3.Session(
                    profile_name=profile,
                    region_name=self.region,
                )
            else:
                session = boto3.Session(
                    region_name=self.region,
                )

            self.client = session.client("bedrock-runtime")

        except (BotoCoreError, ValueError) as exc:
            logger.exception("Unable to initialize Bedrock client.")
            raise RuntimeError(
                "Bedrock client initialization failed."
            ) from exc

    def investigate(self, incident):
        """Send an incident to the configured foundation model."""

        prompt = f"""
You are an enterprise data quality investigation assistant.

Analyze the following data quality incident.

Incident:
{json.dumps(incident, indent=2, default=str)}

Return a JSON object containing exactly these fields:
- root_cause
- business_impact
- recommended_action
- priority

Priority must be HIGH, MEDIUM, or LOW.

Do not invent facts. Clearly distinguish likely causes from confirmed facts.
Return JSON only.
"""

        try:
            response = self.client.converse(
                modelId=self.model_id,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"text": prompt}
                        ],
                    }
                ],
                inferenceConfig={
                    "maxTokens": 700,
                    "temperature": 0.2,
                },
            )

            text = response["output"]["message"]["content"][0]["text"]

            return json.loads(text)

        except NoCredentialsError as exc:
            logger.exception("AWS credentials are unavailable.")
            raise RuntimeError(
                "AWS credentials are unavailable."
            ) from exc

        except (ClientError, BotoCoreError) as exc:
            logger.exception("Amazon Bedrock request failed.")
            raise RuntimeError(
                "Amazon Bedrock request failed."
            ) from exc

        except (KeyError, IndexError, json.JSONDecodeError) as exc:
            logger.exception("Invalid model response.")
            raise RuntimeError(
                "The model returned an invalid response."
            ) from exc
