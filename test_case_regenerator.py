import re

from test_case_generator import generate_with_fallback
from test_case_validator import validate_requirement_coverage

MAX_REGENERATION_ATTEMPTS = 2


def extract_missing_requirements(requirements, missing_ids):
    """Extract only uncovered functional requirements."""

    missing_requirements = []

    for line in requirements.splitlines():

        match = re.match(r"^\s*(FR-\d+)\s*:", line, re.IGNORECASE)

        if match and match.group(1).upper() in missing_ids:
            missing_requirements.append(line.strip())

    return "\n".join(missing_requirements)


def assign_unique_ids(test_cases):
    """Assign unique sequential test case IDs."""

    return [
        tc.model_copy(update={"test_case_id": f"TC{index:03d}"})
        for index, tc in enumerate(test_cases, start=1)
    ]


def regenerate_missing_test_cases(issue_id, requirements, test_cases):

    test_cases = list(test_cases)

    for attempt in range(1, MAX_REGENERATION_ATTEMPTS + 1):

        coverage = validate_requirement_coverage(requirements, test_cases)

        missing_ids = coverage["missing_ids"]

        if not missing_ids:
            break

        print(f"\nRegeneration Attempt: " f"{attempt}/{MAX_REGENERATION_ATTEMPTS}")

        print(f"Missing Requirements: {missing_ids}")

        missing_requirements = extract_missing_requirements(requirements, missing_ids)

        payload = {
            "issue_id": issue_id,
            "summary": "Generate tests for missing requirements",
            "requirements": (
                "Generate test cases ONLY for the following "
                "uncovered functional requirements.\n"
                "Do not generate tests for other requirements.\n"
                "Generate 1-3 relevant test cases per requirement.\n\n"
                f"{missing_requirements}"
            ),
        }

        result = generate_with_fallback(payload)

        accepted_cases = []

        for tc in result.test_cases:

            mapped_ids = set(re.findall(r"\bFR-\d+\b", tc.requirement_id.upper()))

            if mapped_ids and mapped_ids.issubset(set(missing_ids)):
                accepted_cases.append(tc)

        test_cases.extend(accepted_cases)

        print(f"Additional Test Cases Accepted: " f"{len(accepted_cases)}")

        updated_coverage = validate_requirement_coverage(requirements, test_cases)

        print(
            f"Updated Requirement Coverage: "
            f"{updated_coverage['coverage_percentage']}%"
        )

        if updated_coverage["missing_ids"] == missing_ids:
            print("No coverage improvement. Stopping regeneration.")
            break

    return assign_unique_ids(test_cases)
