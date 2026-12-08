
import json
import logging
import os
from datetime import UTC, datetime
from pathlib import Path


class CloudWatchMonitor:
    """Structured application logging for local and AWS environments."""

    def __init__(self):
        self.provider = os.getenv(
            "MONITORING_PROVIDER",
            "local",
        ).strip().lower()

        if self.provider not in ("local", "cloudwatch"):
            raise ValueError(
                "MONITORING_PROVIDER must be 'local' "
                "or 'cloudwatch'."
            )

        self.logger = logging.getLogger(
            "data_quality_monitor"
        )

        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(
                logging.Formatter("%(message)s")
            )
            self.logger.addHandler(handler)

        self.log_file = Path(
            "reports/application_monitoring.jsonl"
        )

        self.log_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def record_event(
        self,
        event_type,
        status,
        details,
        severity="INFO",
    ):
        """Record one structured monitoring event."""

        event = {
            "timestamp": datetime.now(
                UTC
            ).isoformat(),
            "event_type": event_type,
            "status": status,
            "severity": severity.upper(),
            "details": details,
        }

        log_line = json.dumps(
            event,
            ensure_ascii=False,
        )

        self.logger.info(log_line)

        with self.log_file.open(
            "a",
            encoding="utf-8",
        ) as file:
            file.write(log_line + "\n")

        return event

    def record_investigation(
        self,
        dataset,
        record_id,
        priority,
        investigation_method,
    ):
        return self.record_event(
            event_type="INCIDENT_INVESTIGATION",
            status="COMPLETED",
            severity=priority,
            details={
                "dataset": dataset,
                "record_id": record_id,
                "priority": priority,
                "investigation_method": investigation_method,
            },
        )

    def record_notification(
        self,
        dataset,
        record_id,
        status,
        provider,
    ):
        return self.record_event(
            event_type="INCIDENT_NOTIFICATION",
            status=status,
            severity="ERROR" if status == "FAILED" else "INFO",
            details={
                "dataset": dataset,
                "record_id": record_id,
                "notification_provider": provider,
            },
        )
