import re


def normalize_text(text: str) -> str:
    """Normalize text for case-insensitive comparison."""
    return re.sub(r"\s+", " ", text.strip().lower())


def detect_duplicate_test_cases(test_cases):
    """Identify duplicate IDs and duplicate test scenarios."""

    seen_ids = {}
    seen_scenarios = {}
    duplicates = []

    for tc in test_cases:

        test_case_id = normalize_text(tc.test_case_id)

        scenario = (
            normalize_text(tc.title),
            normalize_text(tc.preconditions),
            tuple(normalize_text(step) for step in tc.test_steps),
            normalize_text(tc.test_data),
            normalize_text(tc.expected_result),
        )

        # Check duplicate test case IDs
        if test_case_id in seen_ids:
            duplicates.append(
                {
                    "test_case_id": tc.test_case_id,
                    "title": tc.title,
                    "reason": "Duplicate test case ID",
                    "duplicate_of": seen_ids[test_case_id],
                }
            )
        else:
            seen_ids[test_case_id] = tc.test_case_id

        # Check duplicate test scenarios
        if scenario in seen_scenarios:
            duplicates.append(
                {
                    "test_case_id": tc.test_case_id,
                    "title": tc.title,
                    "reason": "Duplicate test scenario",
                    "duplicate_of": seen_scenarios[scenario],
                }
            )
        else:
            seen_scenarios[scenario] = tc.test_case_id

    return duplicates


def extract_requirement_ids(requirements: str):
    """Extract functional requirement IDs from Jira requirements."""

    return set(re.findall(r"^\s*(FR-\d+)\s*:", requirements.upper(), re.MULTILINE))


def validate_requirement_coverage(requirements, test_cases):
    """Validate requirement traceability and coverage."""

    expected_ids = extract_requirement_ids(requirements)

    covered_ids = set()
    invalid_ids = set()
    unmapped_test_cases = []

    for tc in test_cases:

        requirement_ids = set(re.findall(r"\bFR-\d+\b", tc.requirement_id.upper()))

        if not requirement_ids:
            unmapped_test_cases.append(tc.test_case_id)

        covered_ids.update(requirement_ids & expected_ids)
        invalid_ids.update(requirement_ids - expected_ids)

    missing_ids = expected_ids - covered_ids

    coverage_percentage = (
        round(len(covered_ids) / len(expected_ids) * 100, 2) if expected_ids else None
    )

    return {
        "total_requirements": len(expected_ids),
        "covered_requirements": len(covered_ids),
        "coverage_percentage": coverage_percentage,
        "covered_ids": sorted(covered_ids),
        "missing_ids": sorted(missing_ids),
        "invalid_ids": sorted(invalid_ids),
        "unmapped_test_cases": unmapped_test_cases,
    }
