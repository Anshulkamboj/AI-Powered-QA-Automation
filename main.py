from test_case_generator import generate_test_cases
from google_sheets_client import export_test_cases

from test_case_validator import (
    detect_duplicate_test_cases,
    validate_requirement_coverage,
)

from test_case_regenerator import regenerate_missing_test_cases


def main():

    print("=" * 60)
    print("AI POWERED QA AUTOMATION")
    print("=" * 60)

    issue_id = input("Enter Jira Issue ID: ").strip().upper()

    if not issue_id:
        print("Jira Issue ID is required.")
        return 1

    try:

        print("\n[1/6] Fetching Jira requirements...")

        result, requirements = generate_test_cases(issue_id, include_requirements=True)

        test_cases = result.test_cases

        print(f"\n[2/6] Generated {len(test_cases)} test cases.")

        print("\n[3/6] Performing initial validation...")

        duplicates = detect_duplicate_test_cases(test_cases)

        coverage = validate_requirement_coverage(requirements, test_cases)

        print(f"Initial Requirement Coverage: " f"{coverage['coverage_percentage']}%")

        print(f"Missing Requirements: {coverage['missing_ids']}")
        print(f"Duplicate Findings: {len(duplicates)}")

        print("\n[4/6] Evaluating regeneration requirement...")

        # Do not hide existing validation defects
        if (
            duplicates
            or coverage["invalid_ids"]
            or coverage["unmapped_test_cases"]
            or not coverage["total_requirements"]
        ):
            print("Regeneration skipped due to validation issues.")

        elif coverage["missing_ids"]:

            print("Incomplete coverage detected.")
            print("Starting automatic regeneration...")

            test_cases = regenerate_missing_test_cases(
                issue_id, requirements, test_cases
            )

        else:
            print("Regeneration not required.")

        print("\n[5/6] Performing final quality validation...")

        duplicates = detect_duplicate_test_cases(test_cases)

        coverage = validate_requirement_coverage(requirements, test_cases)

        print("\n" + "=" * 60)
        print("FINAL TEST CASE QUALITY REPORT")
        print("=" * 60)

        print(f"Total Test Cases: {len(test_cases)}")
        print(f"Total Requirements: {coverage['total_requirements']}")
        print(f"Covered Requirements: {coverage['covered_requirements']}")
        print(f"Requirement ID Coverage: {coverage['coverage_percentage']}%")
        print(f"Duplicate Findings: {len(duplicates)}")
        print(f"Missing Requirements: {coverage['missing_ids']}")
        print(f"Invalid Requirements: {coverage['invalid_ids']}")
        print(f"Unmapped Test Cases: {coverage['unmapped_test_cases']}")

        if duplicates:

            print("\nDuplicate Test Case Details:")

            for duplicate in duplicates:
                print(
                    f"{duplicate['test_case_id']} | "
                    f"{duplicate['reason']} | "
                    f"Duplicate of: {duplicate['duplicate_of']}"
                )

        quality_gate_passed = (
            bool(test_cases)
            and coverage["total_requirements"] > 0
            and coverage["coverage_percentage"] == 100
            and not duplicates
            and not coverage["missing_ids"]
            and not coverage["invalid_ids"]
            and not coverage["unmapped_test_cases"]
        )

        if not quality_gate_passed:

            print("\nQUALITY GATE: FAILED")
            print("Export blocked due to validation issues.")

            return 1

        print("\nQUALITY GATE: PASSED")

        print("\n[6/6] Exporting to Google Sheets...")

        export_test_cases(issue_id, test_cases)

        print("\nWorkflow completed successfully!")

        return 0

    except Exception as error:

        print(f"\nWorkflow failed: {error}")

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
