import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

SPREADSHEET_NAME = "AI Generated Test Cases"
WORKSHEET_NAME = "Test Cases"

HEADERS = [
    "Jira Issue ID",
    "Test Case ID",
    "Requirement ID",
    "Test Case Title",
    "Test Type",
    "Priority",
    "Preconditions",
    "Test Steps",
    "Test Data",
    "Expected Result",
    "Execution Status",
]


def get_worksheet():

    credentials = Credentials.from_service_account_file(
        "credentials.json", scopes=SCOPES
    )

    client = gspread.authorize(credentials)

    spreadsheet = client.open(SPREADSHEET_NAME)

    return spreadsheet.worksheet(WORKSHEET_NAME)


def export_test_cases(issue_id, test_cases):

    worksheet = get_worksheet()

    rows = []

    for tc in test_cases:

        steps = "\n".join(
            f"{index}. {step}" for index, step in enumerate(tc.test_steps, start=1)
        )

        rows.append(
            [
                issue_id,
                tc.test_case_id,
                tc.requirement_id,
                tc.title,
                tc.test_type,
                tc.priority,
                tc.preconditions,
                steps,
                tc.test_data,
                tc.expected_result,
                "Not Executed",
            ]
        )

    # Create column headers
    worksheet.update(range_name="A1:K1", values=[HEADERS])

    # Export all test cases in a single batch
    worksheet.append_rows(rows, value_input_option="RAW")

    # Format header
    worksheet.format(
        "A1:K1",
        {
            "backgroundColor": {"red": 0.12, "green": 0.35, "blue": 0.65},
            "textFormat": {
                "bold": True,
                "foregroundColor": {"red": 1, "green": 1, "blue": 1},
            },
        },
    )

    worksheet.freeze(rows=1)

    print(f"{len(rows)} test cases exported successfully!")
