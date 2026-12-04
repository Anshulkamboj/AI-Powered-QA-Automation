from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from test_case_generator import TestCase, generate_test_cases

from test_case_validator import (
    detect_duplicate_test_cases,
    validate_requirement_coverage,
)

from test_case_regenerator import regenerate_missing_test_cases

from google_sheets_client import export_test_cases


class QAState(TypedDict, total=False):
    issue_id: str
    requirements: str
    test_cases: list[TestCase]
    coverage: dict
    duplicates: list
    regeneration_attempted: bool
    quality_gate_passed: bool
    status: str


# Node 1: Generate test cases
def generate_node(state: QAState):

    print("\n[NODE] GENERATE TEST CASES")

    result, requirements = generate_test_cases(
        state["issue_id"], include_requirements=True
    )

    print(f"Generated: {len(result.test_cases)} test cases")

    return {
        "requirements": requirements,
        "test_cases": result.test_cases,
        "regeneration_attempted": False,
    }


# Node 2: Validate test cases
def validate_node(state: QAState):

    print("\n[NODE] VALIDATE TEST CASES")

    test_cases = state["test_cases"]

    coverage = validate_requirement_coverage(state["requirements"], test_cases)

    duplicates = detect_duplicate_test_cases(test_cases)

    quality_gate_passed = (
        bool(test_cases)
        and coverage["total_requirements"] > 0
        and coverage["coverage_percentage"] == 100
        and not duplicates
        and not coverage["missing_ids"]
        and not coverage["invalid_ids"]
        and not coverage["unmapped_test_cases"]
    )

    print(f"Total Test Cases: {len(test_cases)}")
    print(f"Coverage: {coverage['coverage_percentage']}%")
    print(f"Missing Requirements: {coverage['missing_ids']}")
    print(f"Invalid Requirements: {coverage['invalid_ids']}")
    print(f"Unmapped Test Cases: {coverage['unmapped_test_cases']}")
    print(f"Duplicate Findings: {len(duplicates)}")

    return {
        "coverage": coverage,
        "duplicates": duplicates,
        "quality_gate_passed": quality_gate_passed,
    }


# Conditional routing
def route_after_validation(state: QAState):

    if state["quality_gate_passed"]:
        return "export"

    coverage = state["coverage"]

    can_regenerate = (
        coverage["total_requirements"] > 0
        and bool(coverage["missing_ids"])
        and not state["duplicates"]
        and not coverage["invalid_ids"]
        and not coverage["unmapped_test_cases"]
        and not state["regeneration_attempted"]
    )

    if can_regenerate:
        return "regenerate"

    return "reject"


# Node 3: Regenerate missing test cases
def regenerate_node(state: QAState):

    print("\n[NODE] REGENERATE MISSING TEST CASES")

    test_cases = regenerate_missing_test_cases(
        state["issue_id"], state["requirements"], state["test_cases"]
    )

    return {"test_cases": test_cases, "regeneration_attempted": True}


# Node 4: Export validated test cases
def export_node(state: QAState):

    print("\n[NODE] EXPORT TEST CASES")
    print("QUALITY GATE: PASSED")

    export_test_cases(state["issue_id"], state["test_cases"])

    return {"status": "SUCCESS"}


# Node 5: Reject invalid test cases
def reject_node(state: QAState):

    print("\n[NODE] REJECT TEST CASES")
    print("QUALITY GATE: FAILED")
    print("Google Sheets export blocked.")

    return {"status": "FAILED"}


# Build LangGraph workflow
def build_workflow():

    workflow = StateGraph(QAState)

    workflow.add_node("generate", generate_node)
    workflow.add_node("validate", validate_node)
    workflow.add_node("regenerate", regenerate_node)
    workflow.add_node("export", export_node)
    workflow.add_node("reject", reject_node)

    workflow.add_edge(START, "generate")
    workflow.add_edge("generate", "validate")

    workflow.add_conditional_edges(
        "validate",
        route_after_validation,
        {"regenerate": "regenerate", "export": "export", "reject": "reject"},
    )

    workflow.add_edge("regenerate", "validate")
    workflow.add_edge("export", END)
    workflow.add_edge("reject", END)

    return workflow.compile()


def main():

    print("=" * 60)
    print("AI QA AUTOMATION - LANGGRAPH WORKFLOW")
    print("=" * 60)

    issue_id = input("Enter Jira Issue ID: ").strip().upper()

    if not issue_id:
        print("Jira Issue ID is required.")
        return 1

    try:

        app = build_workflow()

        result = app.invoke({"issue_id": issue_id})

        print("\n" + "=" * 60)
        print("FINAL WORKFLOW REPORT")
        print("=" * 60)

        print(f"Jira Issue: {issue_id}")
        print(f"Total Test Cases: {len(result['test_cases'])}")
        print(f"Coverage: {result['coverage']['coverage_percentage']}%")
        print(f"Regeneration Attempted: {result['regeneration_attempted']}")
        print(f"Workflow Status: {result['status']}")

        return 0 if result["status"] == "SUCCESS" else 1

    except Exception as error:

        print(f"\nWorkflow failed: {error}")

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
