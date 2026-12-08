
import json
import logging
import os
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv

from src.aws.cloudwatch_monitor import CloudWatchMonitor
from src.investigation.incident_investigator import (
    investigate_incident,
)
from src.notifications.sns_notifier import SNSNotifier

load_dotenv()

logger = logging.getLogger(__name__)

INPUT_PATH = Path("reports/incident_report.json")
OUTPUT_PATH = Path("reports/ai_investigated_incident_report.json")


class InvestigationAgent:
    """Coordinates investigation, notifications, and monitoring."""

    def __init__(self):
        self.provider = os.getenv(
            "AI_PROVIDER", "local"
        ).strip().lower()

        self.fallback_enabled = (
            os.getenv("AI_FALLBACK_TO_RULES", "true").lower()
            == "true"
        )

        self.bedrock_client = None

        if self.provider not in ("local", "bedrock"):
            raise ValueError(
                "AI_PROVIDER must be 'local' or 'bedrock'."
            )

        if self.provider == "bedrock":
            from src.agents.bedrock_client import BedrockClient

            self.bedrock_client = BedrockClient()

        self.notifier = SNSNotifier()
        self.monitor = CloudWatchMonitor()

    def investigate(self, incident):
        """Investigate one incident using the selected provider."""

        if self.provider == "local":
            result = investigate_incident(incident)
            result["investigation_method"] = "RULE_BASED"
            return result

        try:
            ai_result = self.bedrock_client.investigate(incident)

            priority = str(
                ai_result["priority"]
            ).upper()

            if priority not in ("HIGH", "MEDIUM", "LOW"):
                raise ValueError(
                    "AI returned an unsupported priority."
                )

            return {
                **incident,
                "root_cause": ai_result["root_cause"],
                "impact": ai_result["business_impact"],
                "recommendation": ai_result["recommended_action"],
                "priority": priority,
                "investigation_method": "AI_BEDROCK",
                "investigation_status": "INVESTIGATED",
            }

        except Exception as exc:
            if not self.fallback_enabled:
                raise

            logger.warning(
                "Bedrock investigation failed for %s. "
                "Using rule-based fallback. Error: %s",
                incident.get("record_id"),
                exc,
            )

            result = investigate_incident(incident)

            result["investigation_method"] = (
                "RULE_BASED_FALLBACK"
            )
            result["investigation_status"] = (
                "INVESTIGATED_WITH_FALLBACK"
            )

            return result

    def run(self):
        """Investigate incidents, notify the team, and record monitoring events."""

        if not INPUT_PATH.exists():
            raise FileNotFoundError(
                "Incident report not found. "
                "Run the quality engine first."
            )

        with INPUT_PATH.open(encoding="utf-8") as file:
            report = json.load(file)

        incidents = report.get("incidents", [])

        print("=" * 60)
        print("AI-ASSISTED DATA QUALITY INVESTIGATION")
        print("=" * 60)

        print(f"\nSelected provider: {self.provider.upper()}")
        print(f"Incidents to investigate: {len(incidents)}")

        investigated = []
        priority_summary = Counter()
        method_summary = Counter()
        notification_summary = Counter()

        for incident in incidents:
            result = self.investigate(incident)
            investigated.append(result)

            priority = result["priority"]
            priority_summary[priority] += 1
            method_summary[result["investigation_method"]] += 1

            try:
                self.monitor.record_investigation(
                    dataset=result["dataset"],
                    record_id=result.get("record_id"),
                    priority=priority,
                    investigation_method=result["investigation_method"],
                )
            except Exception:
                logger.exception(
                    "Investigation monitoring failed for %s",
                    result.get("record_id"),
                )

            if priority == "HIGH":
                try:
                    notification_result = (
                        self.notifier.send_incident_notification(
                            result
                        )
                    )

                    if notification_result.get("status") == "SUCCESS":
                        notification_summary["sent"] += 1
                        notification_status = "SUCCESS"
                    else:
                        notification_summary["failed"] += 1
                        notification_status = "FAILED"

                except Exception:
                    notification_summary["failed"] += 1
                    notification_status = "FAILED"

                    logger.exception(
                        "Notification failed for incident %s",
                        result.get("record_id"),
                    )

                try:
                    self.monitor.record_notification(
                        dataset=result["dataset"],
                        record_id=result.get("record_id"),
                        status=notification_status,
                        provider=self.notifier.provider,
                    )
                except Exception:
                    logger.exception(
                        "Notification monitoring failed for %s",
                        result.get("record_id"),
                    )

            else:
                notification_summary["skipped"] += 1

        output_report = {
            **report,
            "investigation_provider": self.provider,
            "investigation_summary": {
                "investigated_incidents": len(investigated),
                "priority_summary": dict(priority_summary),
                "method_summary": dict(method_summary),
                "notification_summary": dict(notification_summary),
            },
            "incidents": investigated,
        }

        OUTPUT_PATH.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with OUTPUT_PATH.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                output_report,
                file,
                indent=4,
                ensure_ascii=False,
            )

        print("\nINVESTIGATION SUMMARY")
        print(f"Investigated: {len(investigated)}")

        for priority, count in sorted(priority_summary.items()):
            print(f"{priority}: {count}")

        print("\nINVESTIGATION METHODS")

        for method, count in sorted(method_summary.items()):
            print(f"{method}: {count}")

        print("\nNOTIFICATION SUMMARY")
        print(f"Sent: {notification_summary['sent']}")
        print(f"Failed: {notification_summary['failed']}")
        print(f"Skipped: {notification_summary['skipped']}")

        print(
            "\nMONITORING LOG:",
            self.monitor.log_file,
        )

        print(f"\nReport saved: {OUTPUT_PATH}")
        print("\nINVESTIGATION, NOTIFICATION AND MONITORING COMPLETED")

        return output_report


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    agent = InvestigationAgent()
    agent.run()
