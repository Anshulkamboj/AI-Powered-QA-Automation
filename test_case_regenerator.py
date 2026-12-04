import re

from requirement_parser import extract_requirements
from test_case_generator import (
    generate_with_fallback,
    BATCH_SIZE,
)
from test_case_validator import validate_requirement_coverage

MAX_REGENERATION_ATTEMPTS = 2


def extract_missing_requirements(requirements, missing_ids):
    """Extract complete uncovered functional requirements."""

    missing_ids = set(missing_ids)

    return "\n".join(
        requirement
        for requirement in extract_requirements(requirements)
        if re.match(
            r"FR-\d+",
            requirement,
            re.IGNORECASE,
        )
        .group()
        .upper()
        in missing_ids
    )


def assign_unique_ids(test_cases):

    return [
        tc.model_copy(update={"test_case_id": f"TC{index:03d}"})
        for index, tc in enumerate(test_cases, start=1)
    ]


def regenerate_missing_test_cases(
    issue_id,
    requirements,
    test_cases,
):

    test_cases = list(test_cases)

    for attempt in range(
        1,
        MAX_REGENERATION_ATTEMPTS + 1,
    ):

        coverage = validate_requirement_coverage(
            requirements,
            test_cases,
        )

        missing_ids = coverage["missing_ids"]

        if not missing_ids:
            break

        print(f"\nRegeneration Attempt: " f"{attempt}/{MAX_REGENERATION_ATTEMPTS}")

        print(f"Missing Requirements: {missing_ids}")

        missing_requirements = extract_requirements(
            extract_missing_requirements(
                requirements,
                missing_ids,
            )
        )

        batches = [
            missing_requirements[i : i + BATCH_SIZE]
            for i in range(
                0,
                len(missing_requirements),
                BATCH_SIZE,
            )
        ]

        for index, batch in enumerate(batches, start=1):

            print(f"Regeneration batch " f"{index}/{len(batches)}")

            target_ids = {
                re.match(
                    r"FR-\d+",
                    requirement,
                    re.IGNORECASE,
                )
                .group()
                .upper()
                for requirement in batch
            }

            payload = {
                "issue_id": issue_id,
                "summary": ("Generate tests for missing requirements"),
                "requirements": "\n".join(batch),
                "context": requirements,
            }

            result = generate_with_fallback(payload)

            accepted_cases = []

            for tc in result.test_cases:

                mapped_ids = set(
                    re.findall(
                        r"\bFR-\d+\b",
                        tc.requirement_id.upper(),
                    )
                )

                if mapped_ids and mapped_ids.issubset(target_ids):
                    accepted_cases.append(tc)

            test_cases.extend(accepted_cases)

            print(f"Additional Test Cases Accepted: " f"{len(accepted_cases)}")

        updated_coverage = validate_requirement_coverage(
            requirements,
            test_cases,
        )

        print(
            f"Updated Requirement Coverage: "
            f"{updated_coverage['coverage_percentage']}%"
        )

        if updated_coverage["missing_ids"] == missing_ids:

            print("No coverage improvement. " "Stopping regeneration.")

            break

    return assign_unique_ids(test_cases)
