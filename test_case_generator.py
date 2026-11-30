from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import Literal

from jira_client import get_jira_issue, extract_text

load_dotenv()


# Define test case structure
class TestCase(BaseModel):
    test_case_id: str
    requirement_id: str
    title: str
    test_type: Literal["Positive", "Negative", "Boundary", "Edge"]
    priority: Literal["High", "Medium", "Low"]
    preconditions: str
    test_steps: list[str]
    test_data: str
    expected_result: str


class TestSuite(BaseModel):
    test_cases: list[TestCase] = Field(description="Generated test cases")


# Configure AI model
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", timeout=120, max_retries=0)


# Define prompt
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
        You are a Senior QA Engineer.

        Generate comprehensive test cases based on
        the provided software requirements.

        Rules:
        1. Cover all functional requirements.
        2. Include positive and negative scenarios.
        3. Include boundary values and edge cases.
        4. Maintain requirement traceability.
        5. Avoid duplicate test cases.
        6. Provide clear steps and expected results.
        7. Do not invent unsupported requirements.
        8. Generate approximately 25-35 test cases.
        """,
        ),
        (
            "human",
            """
        Jira Issue: {issue_id}
        Summary: {summary}

        Requirements:
        {requirements}
        """,
        ),
    ]
)


# Create structured output
structured_llm = llm.with_structured_output(TestSuite)


# Create LangChain chain
chain = prompt | structured_llm


def generate_test_cases(issue_id):

    issue = get_jira_issue(issue_id)

    summary = issue["fields"]["summary"]

    requirements = extract_text(issue["fields"]["description"])

    print("Generating test cases...", flush=True)

    result = chain.invoke(
        {"issue_id": issue_id, "summary": summary, "requirements": requirements}
    )

    return result


if __name__ == "__main__":

    issue_id = input("Enter Jira Issue ID: ").strip()

    result = generate_test_cases(issue_id)

    print(f"\nTotal Test Cases: {len(result.test_cases)}")

    for tc in result.test_cases:
        print("\n" + "=" * 60)
        print(tc.model_dump_json(indent=4))
