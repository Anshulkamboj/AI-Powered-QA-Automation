import os
import requests
from dotenv import load_dotenv

load_dotenv()

JIRA_BASE_URL = os.getenv("JIRA_BASE_URL")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")


def get_jira_issue(issue_id):

    url = f"{JIRA_BASE_URL}/rest/api/3/issue/{issue_id}"

    response = requests.get(
        url,
        auth=(JIRA_EMAIL, JIRA_API_TOKEN),
        headers={"Accept": "application/json"},
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


def extract_text(node):

    if not node:
        return ""

    if node.get("type") == "text":
        return node.get("text", "")

    children = node.get("content", [])

    separator = "" if node.get("type") in ("paragraph", "heading") else "\n"

    return separator.join(extract_text(child) for child in children)


if __name__ == "__main__":

    issue_id = input("Enter Jira Issue ID: ")

    issue = get_jira_issue(issue_id)

    summary = issue["fields"]["summary"]

    description = extract_text(issue["fields"]["description"])

    print("Issue ID:", issue["key"])
    print("Summary:", summary)
    print("\nRequirements:\n")
    print(description)
