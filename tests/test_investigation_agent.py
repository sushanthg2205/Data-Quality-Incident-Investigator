
import json

from src.agents.investigation_agent import InvestigationAgent

SAMPLE_INCIDENT = {
    "dataset": "customers",
    "rule_id": "CUSTOMER_MISSING_EMAIL",
    "severity": "MEDIUM",
    "row_number": 5,
    "record_id": "CUST0004",
    "column": "email",
    "description": "Missing value in email",
    "observed_value": None,
}


class SuccessfulBedrockMock:
    """Simulates a successful Bedrock response."""

    def investigate(self, incident):
        return {
            "root_cause": "Customer email was not supplied.",
            "business_impact": "Customer communication may fail.",
            "recommended_action": "Request the missing email.",
            "priority": "MEDIUM",
        }


class FailedBedrockMock:
    """Simulates a Bedrock service failure."""

    def investigate(self, incident):
        raise RuntimeError("Simulated Bedrock service failure")


def test_local_investigation():
    agent = InvestigationAgent()

    result = agent.investigate(SAMPLE_INCIDENT)

    assert result["investigation_method"] == "RULE_BASED"
    assert result["priority"] == "MEDIUM"
    assert result["investigation_status"] == "INVESTIGATED"
    assert result["root_cause"]


def test_successful_bedrock_investigation():
    agent = InvestigationAgent()

    # Replace the real client with a simulated response.
    agent.provider = "bedrock"
    agent.bedrock_client = SuccessfulBedrockMock()

    result = agent.investigate(SAMPLE_INCIDENT)

    assert result["investigation_method"] == "AI_BEDROCK"
    assert result["priority"] == "MEDIUM"
    assert result["investigation_status"] == "INVESTIGATED"


def test_bedrock_failure_uses_rule_fallback():
    agent = InvestigationAgent()

    # Simulate Bedrock being selected but unavailable.
    agent.provider = "bedrock"
    agent.bedrock_client = FailedBedrockMock()
    agent.fallback_enabled = True

    result = agent.investigate(SAMPLE_INCIDENT)

    assert result["investigation_method"] == "RULE_BASED_FALLBACK"
    assert result["investigation_status"] == (
        "INVESTIGATED_WITH_FALLBACK"
    )
    assert result["priority"] == "MEDIUM"


def test_agent_generates_investigation_report(tmp_path, monkeypatch):
    import src.agents.investigation_agent as agent_module

    input_path = tmp_path / "incident_report.json"
    output_path = tmp_path / "ai_investigated_incident_report.json"

    input_report = {
        "project": "Data Quality Incident Investigator",
        "total_incidents": 1,
        "incidents": [SAMPLE_INCIDENT],
    }

    input_path.write_text(
        json.dumps(input_report),
        encoding="utf-8",
    )

    monkeypatch.setattr(
        agent_module,
        "INPUT_PATH",
        input_path,
    )

    monkeypatch.setattr(
        agent_module,
        "OUTPUT_PATH",
        output_path,
    )

    agent = InvestigationAgent()
    result = agent.run()

    assert output_path.exists()
    assert result["investigation_summary"]["investigated_incidents"] == 1
    assert result["investigation_summary"]["method_summary"] == {
        "RULE_BASED": 1
    }
