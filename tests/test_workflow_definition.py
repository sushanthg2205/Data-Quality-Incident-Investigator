
import json
from pathlib import Path

WORKFLOW_PATH = Path(
    "workflows/incident_investigation_workflow.asl.json"
)


def load_workflow():
    with WORKFLOW_PATH.open(encoding="utf-8") as file:
        return json.load(file)


def test_workflow_json_is_valid():
    workflow = load_workflow()

    assert workflow["StartAt"] == "InvestigateIncident"


def test_workflow_contains_required_states():
    workflow = load_workflow()

    states = workflow["States"]

    assert "InvestigateIncident" in states
    assert "CheckInvestigationStatus" in states
    assert "InvestigationSucceeded" in states
    assert "WorkflowFailed" in states


def test_lambda_integration_configuration():
    workflow = load_workflow()

    task = workflow["States"]["InvestigateIncident"]

    assert task["Type"] == "Task"
    assert task["Resource"] == "arn:aws:states:::lambda:invoke"
    assert task["Parameters"]["Payload.$"] == "$"


def test_workflow_checks_lambda_status_code():
    workflow = load_workflow()

    choice = workflow["States"]["CheckInvestigationStatus"]

    assert choice["Type"] == "Choice"
    assert choice["Choices"][0]["Variable"] == (
        "$.lambda_result.statusCode"
    )
    assert choice["Choices"][0]["NumericEquals"] == 200


def test_workflow_has_retry_and_failure_handling():
    workflow = load_workflow()

    task = workflow["States"]["InvestigateIncident"]

    assert len(task["Retry"]) > 0
    assert len(task["Catch"]) > 0


def test_workflow_transition_targets_exist():
    workflow = load_workflow()
    states = workflow["States"]

    for state in states.values():
        if "Next" in state:
            assert state["Next"] in states

        for choice in state.get("Choices", []):
            if "Next" in choice:
                assert choice["Next"] in states

        if "Default" in state:
            assert state["Default"] in states
