from qa_workflow import build_workflow
from ai_reviewer import review_test_cases


def main():

    issue_id = input("Enter Jira Issue ID: ").strip().upper()

    if not issue_id:
        return 1

    try:

        app = build_workflow()

        # Stop before export to review the test suite
        result = app.invoke({"issue_id": issue_id}, interrupt_before=["export"])

        if not result.get("quality_gate_passed"):
            print("Deterministic quality gate failed.")
            return 1

        print("\n[NODE] AI SEMANTIC REVIEW")

        report = review_test_cases(result["requirements"], result["test_cases"])

        print("\n" + "=" * 60)
        print("AI REVIEW REPORT")
        print("=" * 60)

        print(f"Quality Score: {report['quality_score']}/100")
        print(f"Total Findings: {report['total_findings']}")
        print("High Severity Findings:", report["high_severity_findings"])

        for finding in report["findings"]:

            print("\n" + "-" * 50)
            print(f"Test Case: {finding.test_case_id}")
            print(f"Severity: {finding.severity}")
            print(f"Category: {finding.category}")
            print(f"Description: {finding.description}")
            print(f"Recommendation: {finding.recommendation}")

        print("\nReview completed. Export not performed.")

        return 0

    except Exception as error:

        print(f"Review failed: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
