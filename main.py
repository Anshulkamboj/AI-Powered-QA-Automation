from test_case_generator import generate_test_cases
from google_sheets_client import export_test_cases


def main():

    print("=" * 60)
    print("AI POWERED QA AUTOMATION")
    print("=" * 60)

    issue_id = input("Enter Jira Issue ID: ").strip().upper()

    if not issue_id:
        print("Jira Issue ID is required.")
        return

    try:

        print("\n[1/3] Fetching Jira requirements...")

        result = generate_test_cases(issue_id)

        print(f"\n[2/3] Generated " f"{len(result.test_cases)} test cases.")

        print("\n[3/3] Exporting to Google Sheets...")

        export_test_cases(issue_id, result.test_cases)

        print("\nWorkflow completed successfully!")

    except Exception as error:

        print(f"\nWorkflow failed: {error}")


if __name__ == "__main__":
    main()
