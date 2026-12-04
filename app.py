import streamlit as st
import pandas as pd

from qa_workflow import build_workflow
from ai_reviewer import review_test_cases
from google_sheets_client import export_test_cases
from automation_generator import generate_automation_suite
from automation_exporter import create_automation_zip
from requirement_analyzer import analyze_requirements

st.set_page_config(
    page_title="AI Powered QA Automation",
    page_icon="🤖",
    layout="wide",
)


st.title("🤖 AI Powered QA Automation")

st.caption(
    "Jira | Groq | Gemini | LangGraph | "
    "Google Sheets | DeepEval | Playwright | LangSmith"
)


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.header("Configuration")

    issue_id = (
        st.text_input(
            "Jira Issue ID",
            value="SCRUM-5",
        )
        .strip()
        .upper()
    )

    generate_button = st.button(
        "Generate Test Cases",
        type="primary",
        use_container_width=True,
    )


# --------------------------------------------------
# Test Case Generation
# --------------------------------------------------

if generate_button:

    if not issue_id:

        st.error("Enter a valid Jira Issue ID.")

    else:

        for key in (
            "result",
            "review",
            "automation_result",
            "automation_zip",
            "selected_automation_cases",
            "requirement_analysis",
        ):

            st.session_state.pop(key, None)

        try:

            with st.spinner("Generating and validating test cases..."):

                workflow = build_workflow()

                result = workflow.invoke(
                    {"issue_id": issue_id},
                    interrupt_before=["export"],
                )

                st.session_state["result"] = result

        except Exception as error:

            st.error(f"Generation failed: " f"{type(error).__name__}")


# --------------------------------------------------
# Quality Dashboard
# --------------------------------------------------

if "result" in st.session_state:

    result = st.session_state["result"]

    test_cases = result["test_cases"]
    coverage = result["coverage"]
    quality_passed = result["quality_gate_passed"]

    st.subheader(f"Quality Dashboard — {result['issue_id']}")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Test Cases",
        len(test_cases),
    )

    col2.metric(
        "Requirement Coverage",
        (
            f"{coverage['coverage_percentage']}%"
            if coverage["coverage_percentage"] is not None
            else "N/A"
        ),
    )

    col3.metric(
        "Duplicate Findings",
        len(result["duplicates"]),
    )

    col4.metric(
        "Missing Requirements",
        len(coverage["missing_ids"]),
    )

    if quality_passed:

        st.success("QUALITY GATE: PASSED")

    else:

        st.error("QUALITY GATE: FAILED")

    if result["regeneration_attempted"]:

        st.info("Automatic regeneration was performed.")

    if coverage["missing_ids"]:

        st.warning(f"Missing requirements: " f"{coverage['missing_ids']}")

    if coverage["invalid_ids"]:

        st.error(f"Invalid requirements: " f"{coverage['invalid_ids']}")

    if coverage["unmapped_test_cases"]:

        st.error(f"Unmapped test cases: " f"{coverage['unmapped_test_cases']}")

    st.divider()

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "Test Cases",
            "Requirement Coverage",
            "AI Review",
            "Playwright Automation",
            "Requirement Analyzer",
        ]
    )

    # --------------------------------------------------
    # Tab 1: Test Cases
    # --------------------------------------------------

    with tab1:

        records = []

        for tc in test_cases:

            record = tc.model_dump()

            record["test_steps"] = "\n".join(
                f"{index}. {step}"
                for index, step in enumerate(
                    tc.test_steps,
                    start=1,
                )
            )

            records.append(record)

        df = pd.DataFrame(records)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name=(f"{result['issue_id']}_test_cases.csv"),
            mime="text/csv",
            disabled=not quality_passed,
        )

        if st.button(
            "Export to Google Sheets",
            disabled=not quality_passed,
        ):

            try:

                with st.spinner("Exporting test cases..."):

                    export_test_cases(
                        result["issue_id"],
                        test_cases,
                    )

                st.success("Test cases exported successfully!")

            except Exception as error:

                st.error(f"Export failed: " f"{type(error).__name__}")

    # --------------------------------------------------
    # Tab 2: Requirement Coverage
    # --------------------------------------------------

    with tab2:

        st.subheader("Requirement Traceability")

        st.caption(
            "Coverage represents requirement ID mapping, "
            "not complete semantic scenario coverage."
        )

        coverage_records = [
            {
                "Requirement": req,
                "Status": "Covered",
            }
            for req in coverage["covered_ids"]
        ]

        coverage_records.extend(
            [
                {
                    "Requirement": req,
                    "Status": "Missing",
                }
                for req in coverage["missing_ids"]
            ]
        )

        st.dataframe(
            pd.DataFrame(coverage_records),
            use_container_width=True,
            hide_index=True,
        )

        st.bar_chart(
            {
                "Covered": coverage["covered_requirements"],
                "Missing": len(coverage["missing_ids"]),
            }
        )

    # --------------------------------------------------
    # Tab 3: AI Semantic Review
    # --------------------------------------------------

    with tab3:

        st.subheader("AI Semantic Review")

        st.caption("AI-powered test case quality assessment")

        if st.button(
            "Run AI Review",
            disabled=not quality_passed,
        ):

            st.session_state.pop(
                "review",
                None,
            )

            try:

                with st.spinner("Reviewing test case quality..."):

                    st.session_state["review"] = review_test_cases(
                        result["requirements"],
                        test_cases,
                    )

            except Exception as error:

                st.error(f"AI review failed: " f"{type(error).__name__}")

        if "review" in st.session_state:

            report = st.session_state["review"]

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "AI Quality Score",
                f"{report['quality_score']}/100",
            )

            c2.metric(
                "Total Findings",
                report["total_findings"],
            )

            c3.metric(
                "High Severity",
                report["high_severity_findings"],
            )

            st.caption("AI-generated findings require " "human verification.")

            if report["findings"]:

                review_df = pd.DataFrame(
                    [finding.model_dump() for finding in report["findings"]]
                )

                st.dataframe(
                    review_df,
                    use_container_width=True,
                    hide_index=True,
                )

                st.download_button(
                    "Download AI Review CSV",
                    data=review_df.to_csv(index=False).encode("utf-8"),
                    file_name=(f"{result['issue_id']}" "_ai_review.csv"),
                    mime="text/csv",
                )

            else:

                st.success("No issues were identified " "by the AI reviewer.")

            with st.expander("AI Review Summaries"):

                for summary in report["summaries"]:

                    st.write(summary)

    # --------------------------------------------------
    # Tab 4: Playwright Automation
    # --------------------------------------------------

    with tab4:

        st.subheader("AI-Powered Playwright Automation")

        st.caption("Python | PyTest | Page Object Model | " "Static Validation")

        st.warning(
            "Generated scripts are automation drafts. "
            "Application URLs, locators and assertions "
            "require manual verification before execution."
        )

        case_map = {tc.test_case_id: tc for tc in test_cases}

        selected_ids = st.multiselect(
            "Select test cases for automation",
            options=list(case_map.keys()),
            default=list(case_map.keys())[:1],
            format_func=lambda case_id: (f"{case_id} — " f"{case_map[case_id].title}"),
            max_selections=3,
            key="selected_automation_cases",
        )

        st.caption(
            "Maximum 3 test cases per request " "to manage free-tier API limits."
        )

        if st.button(
            "Generate Playwright Scripts",
            type="primary",
            disabled=(not quality_passed or not selected_ids),
        ):

            st.session_state.pop(
                "automation_result",
                None,
            )

            st.session_state.pop(
                "automation_zip",
                None,
            )

            try:

                selected_cases = [case_map[case_id] for case_id in selected_ids]

                with st.spinner("Generating and validating " "Playwright scripts..."):

                    automation_result = generate_automation_suite(selected_cases)

                    st.session_state["automation_result"] = automation_result

                    if automation_result["scripts"]:

                        st.session_state["automation_zip"] = create_automation_zip(
                            automation_result
                        )

            except Exception as error:

                st.error(f"Automation generation failed: " f"{type(error).__name__}")

        if "automation_result" in st.session_state:

            automation_result = st.session_state["automation_result"]

            st.divider()

            a1, a2, a3 = st.columns(3)

            a1.metric(
                "Selected Test Cases",
                automation_result["total"],
            )

            a2.metric(
                "Generated Scripts",
                automation_result["generated"],
            )

            a3.metric(
                "Failed Scripts",
                automation_result["failed"],
            )

            if automation_result["failed"] == 0:

                st.success("All generated scripts passed " "static validation.")

            else:

                st.warning("Some automation scripts " "could not be generated.")

                st.dataframe(
                    pd.DataFrame(automation_result["failures"]),
                    hide_index=True,
                    use_container_width=True,
                )

            st.caption("Application execution status: " "NOT EXECUTED")

            for script in automation_result["scripts"]:

                with st.expander(
                    f"{script.test_case_id} — " f"{script.requirement_id}"
                ):

                    st.markdown("**Page Object**")

                    st.code(
                        script.page_object_code,
                        language="python",
                    )

                    st.markdown("**PyTest Script**")

                    st.code(
                        script.test_code,
                        language="python",
                    )

                    st.markdown("**Assumptions**")

                    for assumption in script.assumptions:

                        st.write(f"• {assumption}")

                    st.markdown("**Required Locators**")

                    for locator in script.required_locators:

                        st.write(f"• {locator}")

            if "automation_zip" in st.session_state:

                st.download_button(
                    label=("Download Playwright Scripts (ZIP)"),
                    data=st.session_state["automation_zip"],
                    file_name=(f"{result['issue_id']}" "_automation_scripts.zip"),
                    mime="application/zip",
                    type="primary",
                )

    # --------------------------------------------------
    # Tab 5: Requirement Analyzer
    # --------------------------------------------------

    with tab5:

        st.subheader("AI Requirement Quality Analyzer")

        st.caption("Requirement Analysis | Testability | " "Business Rule Validation")

        st.info(
            "Identify ambiguous, contradictory and " "incomplete requirements using AI."
        )

        with st.expander("View Original Jira Requirements"):

            st.text(result["requirements"])

        if st.button(
            "Analyze Requirements",
            type="primary",
        ):

            st.session_state.pop(
                "requirement_analysis",
                None,
            )

            try:

                with st.spinner("Analyzing requirement quality..."):

                    st.session_state["requirement_analysis"] = analyze_requirements(
                        result["requirements"]
                    )

            except Exception as error:

                st.error(f"Requirement analysis failed: " f"{type(error).__name__}")

        if "requirement_analysis" in st.session_state:

            analysis = st.session_state["requirement_analysis"]

            st.divider()

            r1, r2, r3, r4 = st.columns(4)

            r1.metric(
                "Requirement Quality",
                f"{analysis['quality_score']}/100",
            )

            r2.metric(
                "Requirements Analyzed",
                analysis["total_requirements"],
            )

            r3.metric(
                "Total Findings",
                analysis["total_findings"],
            )

            r4.metric(
                "Affected Requirements",
                analysis["affected_requirements"],
            )

            st.markdown("### Severity Distribution")

            s1, s2, s3 = st.columns(3)

            s1.metric(
                "High Severity",
                analysis["high_severity_findings"],
            )

            s2.metric(
                "Medium Severity",
                analysis["medium_severity_findings"],
            )

            s3.metric(
                "Low Severity",
                analysis["low_severity_findings"],
            )

            if analysis["high_severity_findings"]:

                st.warning(
                    "High-severity requirement issues "
                    "require stakeholder clarification."
                )

            st.caption(
                "AI findings are advisory and do not "
                "override the deterministic quality gate. "
                "Suggested business rules require "
                "stakeholder approval."
            )

            if analysis["findings"]:

                findings_df = pd.DataFrame(
                    [finding.model_dump() for finding in analysis["findings"]]
                )

                st.markdown("### Requirement Findings")

                st.dataframe(
                    findings_df,
                    use_container_width=True,
                    hide_index=True,
                )

                severity_df = pd.DataFrame(
                    {
                        "Severity": [
                            "High",
                            "Medium",
                            "Low",
                        ],
                        "Findings": [
                            analysis["high_severity_findings"],
                            analysis["medium_severity_findings"],
                            analysis["low_severity_findings"],
                        ],
                    }
                ).set_index("Severity")

                st.bar_chart(severity_df)

                st.download_button(
                    "Download Requirement Analysis CSV",
                    data=findings_df.to_csv(index=False).encode("utf-8"),
                    file_name=(f"{result['issue_id']}" "_requirement_analysis.csv"),
                    mime="text/csv",
                )

            else:

                st.success(
                    "No requirement issues were identified " "by the AI analyzer."
                )

            with st.expander("AI Analysis Summaries"):

                for summary in analysis["summaries"]:

                    st.write(summary)


else:

    st.info("Enter a Jira Issue ID and " "click Generate Test Cases.")
