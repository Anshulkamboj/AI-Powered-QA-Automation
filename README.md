# AI-Powered QA Automation Framework

![Python](https://img.shields.io/badge/Python-3.11-blue)
![LangChain](https://img.shields.io/badge/LangChain-LLM-green)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic_Workflow-green)
![Groq](https://img.shields.io/badge/Groq-LLM-orange)
![Gemini](https://img.shields.io/badge/Gemini-Fallback-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Playwright](https://img.shields.io/badge/Playwright-Automation-green)
![DeepEval](https://img.shields.io/badge/DeepEval-AI_Evaluation-purple)
![LangSmith](https://img.shields.io/badge/LangSmith-Observability-blue)
![Tests](https://img.shields.io/badge/Unit_Tests-24_Passed-brightgreen)
![Version](https://img.shields.io/badge/Version-2.2-orange)

## Project Overview

An intelligent, AI-powered QA automation framework that transforms Jira requirements into structured test cases, validates requirement traceability, performs AI-based quality assessments, and generates Playwright automation scripts.

The framework combines Generative AI, agentic workflow orchestration, deterministic quality gates, AI evaluation, observability, and traditional software testing practices.

Built using Python and designed to operate within available free-tier API quotas.

## Business Objectives

- Reduce manual test design effort.
- Improve requirement-to-test-case traceability.
- Identify missing and duplicate test cases.
- Detect unsupported assumptions in AI-generated test cases.
- Identify ambiguous and incomplete business requirements.
- Accelerate automation script development.
- Improve AI workflow transparency and maintainability.
- Integrate automated quality checks into CI/CD pipelines.

## Key Features

### 1. Jira Requirements Integration

- Dynamic requirements extraction using Jira REST API.
- Atlassian Document Format text extraction.
- Shared multiline functional requirement parser.
- Requirement ID-based traceability.

### 2. AI-Powered Test Case Generation

- Structured test case generation using LangChain.
- Groq as the primary LLM provider.
- Multiple fallback models.
- Google Gemini as an additional fallback provider.
- Pydantic-based structured output validation.
- Batched generation to manage API quotas.
- Positive, negative, boundary and edge case generation.
- Bounded retries for temporary API failures.

### 3. Intelligent Quality Gate

- Duplicate test case ID detection.
- Duplicate scenario detection.
- Missing requirement detection.
- Invalid requirement ID detection.
- Unmapped test case detection.
- Requirement ID coverage calculation.
- Export restricted to validated test suites.

### 4. Automatic Test Case Regeneration

- Identifies uncovered functional requirements.
- Generates additional test cases for missing requirements.
- Preserves supporting requirement context.
- Uses bounded regeneration attempts.
- Revalidates the updated test suite.

### 5. Agentic Workflow Orchestration

- LangGraph-based stateful workflow.
- Dedicated generation, validation, regeneration,
  export and rejection nodes.
- Conditional routing based on quality gate results.
- Automated feedback and correction loop.

### 6. AI Semantic Reviewer

- Requirement alignment assessment.
- Unsupported assumption detection.
- Incorrect expected result detection.
- Unclear test step identification.
- Severity-based findings.
- AI-generated quality scores.
- Batch-specific requirement context.
- Actionable recommendations.
- CSV report export.

### 7. AI Requirement Analyzer

- Ambiguous requirement detection.
- Contradictory requirement detection.
- Missing acceptance criteria identification.
- Incomplete business rule identification.
- Missing boundary condition detection.
- Non-testable requirement identification.
- Requirement quality scoring.
- Severity distribution and recommendations.

### 8. AI-Powered Playwright Automation

- Generates Python Playwright automation drafts.
- PyTest-compatible test scripts.
- Page Object Model architecture.
- Requirement and test case traceability.
- Static Python syntax validation.
- Assertion and page fixture validation.
- Hardcoded wait detection.
- Locator and assumption documentation.
- Downloadable automation ZIP packages.

Generated scripts require application-specific locator,
URL, credential and assertion verification before execution.

### 9. Interactive Streamlit Dashboard

Five integrated dashboard modules:

1. Test Cases
2. Requirement Coverage
3. AI Review
4. Playwright Automation
5. Requirement Analyzer

The dashboard provides quality metrics, traceability,
severity reports, code previews and downloadable artifacts.

### 10. LangSmith Observability

- LangGraph workflow tracing.
- LLM invocation monitoring.
- Prompt and response inspection.
- Model identification.
- Token usage monitoring.
- Execution latency analysis.
- Structured output parsing visibility.

### 11. DeepEval AI Evaluation

- Requirement alignment evaluation using GEval.
- Custom Groq-backed evaluation model.
- Configurable evaluation threshold.
- Positive and negative evaluation examples.
- False positive and false negative reporting.
- Evaluation quality gate.

### 12. CI/CD Integration

- GitHub Actions workflow.
- Python dependency validation.
- Python syntax validation.
- Offline automated unit tests.
- JUnit XML test reports.
- Downloadable CI test artifacts.
- Push and pull request triggers.
- Manual workflow execution.

## System Architecture

```mermaid
flowchart TD
    A[Jira Issue ID] --> B[Jira REST API]
    B --> C[Requirement Extraction]
    C --> D[Shared Requirement Parser]

    D --> E[LangGraph Workflow]
    E --> F[AI Test Case Generation]

    F --> G[Groq Primary Model]
    G -. Temporary Failure .-> H[Groq Fallback Model]
    H -. Temporary Failure .-> I[Gemini Fallback]

    G --> J[Pydantic Structured Output]
    H --> J
    I --> J

    J --> K[Deterministic Validation]
    K --> L{Quality Gate}

    L -->|Missing Requirements| M[Regenerate Missing Tests]
    M --> K

    L -->|Unresolved Validation Failure| N[Reject Test Suite]
    L -->|Passed| O[Validated Test Suite]

    O --> P[Google Sheets Export]
    O --> Q[CSV Export]
    O --> R[AI Semantic Reviewer]
    O --> S[Playwright Script Generator]

    S --> T[Static Validation]
    T --> U[Automation ZIP]

    O --> V[Streamlit Dashboard]
    N --> V
    V --> W[AI Requirement Analyzer]
    D -. Original Requirements .-> W

    E -. Workflow Tracing .-> X[LangSmith]
    R -. LLM Tracing .-> X
    W -. LLM Tracing .-> X

    Y[Evaluation Dataset] --> Z[DeepEval GEval]
```

## LangGraph Workflow

```mermaid
flowchart TD
    A[START] --> B[Generate]
    B --> C[Validate]
    C --> D{Quality Gate}

    D -->|Passed| E[Export]
    D -->|Eligible Missing Requirements| F[Regenerate]
    D -->|Failed| G[Reject]

    F --> C
    E --> H[END]
    G --> H
```

The Streamlit application interrupts the workflow before
automatic export, allowing users to review the results
and explicitly export validated test cases.

## Technology Stack

| Technology        | Purpose                                  |
| ----------------- | ---------------------------------------- |
| Python 3.11       | Core application development             |
| LangChain         | LLM orchestration and prompt composition |
| LangGraph         | Stateful agentic workflow orchestration  |
| Groq              | Primary LLM inference                    |
| Google Gemini     | Additional fallback provider             |
| Pydantic          | Structured output validation             |
| Streamlit         | Interactive QA dashboard                 |
| Pandas            | Tabular reporting and CSV export         |
| LangSmith         | AI observability and workflow tracing    |
| DeepEval          | LLM output evaluation                    |
| Playwright        | Target browser automation framework      |
| PyTest            | Unit testing and generated test scripts  |
| Page Object Model | Reusable automation architecture         |
| Jira REST API     | Requirements extraction                  |
| Google Sheets API | Test case repository                     |
| Google Drive API  | Spreadsheet discovery                    |
| gspread           | Spreadsheet integration                  |
| Requests          | REST API communication                   |
| GitHub Actions    | CI/CD quality checks                     |
| Python-dotenv     | Environment configuration                |

## LLM Configuration

| Provider      | Model               | Role                |
| ------------- | ------------------- | ------------------- |
| Groq          | openai/gpt-oss-120b | Primary             |
| Groq          | openai/gpt-oss-20b  | Secondary           |
| Google Gemini | gemini-4-hydrogen   | Additional fallback |

Model identifiers are configurable through environment
variables. Availability and free-tier quotas depend on
the provider and account configuration.

## Verified Project Results

### Live Integration Results

Jira issue: SCRUM-5

| Metric                        | Observed Result |
| ----------------------------- | --------------: |
| Functional requirements       |              15 |
| Generated test cases          |              30 |
| Requirement ID coverage       |            100% |
| Duplicate findings            |               0 |
| Missing requirements          |               0 |
| Deterministic quality gate    |          PASSED |
| Regeneration required         |              No |
| AI test case quality score    |        93.5/100 |
| AI test case review findings  |               5 |
| High-severity review findings |               1 |
| AI requirement quality score  |          95/100 |
| Requirement analysis findings |               0 |
| LangGraph generation duration |   17.80 seconds |

These results represent a verified sample execution.
AI-generated scores and test case counts may vary
between runs.

### Automatic Regeneration Results

Previously verified execution:

| Metric                          | Observed Result |
| ------------------------------- | --------------: |
| Functional requirements         |              15 |
| Initial test cases              |              13 |
| Initial requirement ID coverage |          53.33% |
| Additional generated test cases |              21 |
| Final test cases                |              34 |
| Final requirement ID coverage   |            100% |
| Duplicate findings              |               0 |
| Quality gate                    |          PASSED |
| Google Sheets export            |      SUCCESSFUL |

### Offline Unit Test Results

| Test Module                       | Passed | Failed |
| --------------------------------- | -----: | -----: |
| Test Case Validator               |      6 |      0 |
| Automation Generator and Exporter |     12 |      0 |
| Requirement Parser                |      6 |      0 |
| Total                             |     24 |      0 |

- Pass rate: 100%
- Observed execution time: 0.86 seconds
- Reported warnings: 0
- AI API calls required: 0

### DeepEval Smoke Evaluation

Evaluation threshold: 0.80

| Evaluation Scenario                    | Score | Classification |
| -------------------------------------- | ----: | -------------- |
| Valid login                            |  0.90 | Accepted       |
| Invalid login                          |  0.90 | Accepted       |
| Incorrect session expiration           |  0.10 | Rejected       |
| Unsupported fingerprint authentication |  0.00 | Rejected       |

- Correct classifications: 4/4
- False positives: 0
- False negatives: 0
- Evaluation errors: 0

These results demonstrate correct classification on a
small smoke dataset, not general-purpose model accuracy.

## Project Structure

```text
AI-Powered-QA-Automation/
|
|-- .github/
|   `-- workflows/
|       `-- ci.yml
|
|-- app.py
|-- main.py
|-- jira_client.py
|-- google_sheets_client.py
|
|-- requirement_parser.py
|-- requirement_analyzer.py
|
|-- test_case_generator.py
|-- test_case_validator.py
|-- test_case_regenerator.py
|
|-- qa_workflow.py
|-- ai_reviewer.py
|-- review_runner.py
|-- ai_evaluation.py
|
|-- automation_generator.py
|-- automation_exporter.py
|
|-- test_validator.py
|-- test_automation.py
|-- test_requirement_parser.py
|-- pytest.ini
|
|-- requirements.txt
|-- .env.example
|-- .gitignore
`-- README.md
```

## Installation and Setup

### Prerequisites

- Python 3.11
- Git
- Jira Cloud account
- Groq API key
- Google Gemini API key for optional fallback
- Google Cloud service account for Sheets export
- LangSmith account for optional tracing

### 1. Clone the Repository

```bash
git clone https://github.com/Anshulkamboj/AI-Powered-QA-Automation.git
cd AI-Powered-QA-Automation
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Update the local `.env` file with your own credentials.

```env
JIRA_BASE_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your_jira_api_token

GROQ_API_KEY=your_groq_api_key
GROQ_PRIMARY_MODEL=openai/gpt-oss-120b
GROQ_FALLBACK_MODEL=openai/gpt-oss-20b

GOOGLE_API_KEY=your_google_api_key
GEMINI_FALLBACK_MODEL=gemini-4-hydrogen

LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=AI-QA-Automation
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
```

Set `LANGSMITH_TRACING=false` if tracing is not required.

Never commit actual API credentials.

### 5. Configure Jira

Create a Jira issue containing functional requirements
with unique IDs.

Example:

```text
User Story:
As a registered user, I want to log in securely.

FR-01: The system shall allow login using valid credentials.

FR-02: The system shall reject invalid credentials.

FR-03: Passwords must contain at least 8 characters.

FR-04: The session shall expire after 30 minutes
of inactivity.
```

The requirement parser expects functional requirement
headers in the FR-number format at the beginning of a line.

### 6. Configure Google Sheets

Required only when exporting test cases to Google Sheets.

1. Create a Google Cloud project.
2. Enable Google Sheets API.
3. Enable Google Drive API.
4. Create a Google service account.
5. Generate a service account JSON credentials file.
6. Rename it to `credentials.json`.
7. Place it in the project root directory.
8. Create a spreadsheet named `AI Generated Test Cases`.
9. Rename its worksheet to `Test Cases`.
10. Share the spreadsheet with the service account
    using Editor permission.

The credentials file must remain local and must not
be committed to GitHub.

## Running the Application

### Streamlit Dashboard

Recommended execution method:

```bash
python -m streamlit run app.py
```

Enter a valid Jira issue ID and select
Generate Test Cases.

The dashboard supports:

- Test case generation and validation.
- Requirement traceability.
- Google Sheets and CSV export.
- AI semantic review.
- Requirement quality analysis.
- Playwright automation generation.
- Automation ZIP downloads.

### LangGraph Command-Line Workflow

```bash
python qa_workflow.py
```

### Standard Command-Line Workflow

```bash
python main.py
```

### Standalone AI Semantic Review

```bash
python review_runner.py
```

### Standalone Requirement Analyzer

```bash
python requirement_analyzer.py
```

### DeepEval Smoke Evaluation

```bash
python ai_evaluation.py
```

## Running Automated Tests

Execute the offline unit test suite:

```bash
python -m pytest test_validator.py test_automation.py test_requirement_parser.py -v
```

Generate a JUnit XML report:

```bash
python -m pytest test_validator.py test_automation.py test_requirement_parser.py -v --junitxml=test-results.xml
```

Validate installed dependencies:

```bash
python -m pip check
```

## Generated Test Case Fields

| Field            | Description                          |
| ---------------- | ------------------------------------ |
| Jira Issue ID    | Source Jira issue                    |
| Test Case ID     | Unique test case identifier          |
| Requirement ID   | Functional requirement mapping       |
| Test Case Title  | Scenario description                 |
| Test Type        | Positive, Negative, Boundary or Edge |
| Priority         | High, Medium or Low                  |
| Preconditions    | Required initial conditions          |
| Test Steps       | Sequential execution instructions    |
| Test Data        | Input data                           |
| Expected Result  | Expected application behavior        |
| Execution Status | Initially Not Executed               |

## Automation Package

Generated Playwright ZIP packages include:

- Python Page Object classes.
- PyTest test scripts.
- Requirement and test case metadata.
- Locator and assumption documentation.
- Static validation status.
- Generation summary.
- Execution dependencies.
- Environment configuration template.
- Execution instructions.

Generated scripts are automation drafts and are not
automatically executed against the target application.

Review the scripts before installing their dependencies
or executing them.

## CI/CD Pipeline

The GitHub Actions workflow performs:

1. Repository checkout.
2. Python 3.11 environment setup.
3. Dependency installation.
4. Dependency consistency validation.
5. Python syntax validation.
6. Offline unit test execution.
7. JUnit XML artifact upload.

The workflow is designed to run without live Jira,
Groq, Gemini, Google Sheets or LangSmith credentials.

Remote CI execution status must be verified in the
GitHub Actions tab.

## Security and Privacy

- API credentials are stored in environment variables.
- Service account credentials remain outside version control.
- Placeholder configuration is provided in `.env.example`.
- Sensitive files are excluded using `.gitignore`.
- Fictional credentials are used in generated test cases.
- Generated automation scripts require human review.
- CI tests do not require live API credentials.
- LangSmith tracing can be disabled.

Jira requirements and generated outputs may be transmitted
to configured AI providers and observability services.

Use synthetic or authorized project data. Do not submit
confidential customer data, production credentials or
restricted information without appropriate approval.

## Current Limitations

- Requirement ID coverage does not guarantee complete
  functional or semantic scenario coverage.
- AI-generated findings require human verification.
- AI quality scores are advisory rather than objective
  measures of software quality.
- Requirement analysis currently runs after generation
  and does not override the deterministic quality gate.
- Requirement parsing depends on FR-number headers.
- Generated Playwright scripts require application-specific
  locator and assertion verification.
- Static validation does not guarantee successful or safe
  browser execution.
- Repeated Google Sheets exports may append duplicate rows.
- LLM availability and free-tier API quotas may vary.
- DeepEval results are based on a limited smoke dataset.
- Full cross-provider fallback behavior requires additional
  controlled testing.

## Future Enhancements

- Pre-generation requirement quality gate.
- Larger AI evaluation datasets.
- Automated locator discovery.
- Controlled Playwright browser execution.
- Self-healing automation strategies.
- Idempotent Google Sheets export.
- Jira test management integration.
- Human-in-the-loop approval workflows.
- Historical quality trend reporting.
- Expanded mocked integration and fallback tests.

## Release History

| Version | Enhancement                                         |
| ------- | --------------------------------------------------- |
| v1.0    | Jira-to-AI test case generation and Sheets export   |
| v1.1    | Deterministic validation and automatic regeneration |
| v1.2    | LangGraph agentic workflow orchestration            |
| v1.3    | AI semantic test case reviewer                      |
| v1.4    | Streamlit quality dashboard                         |
| v1.5    | LangSmith observability                             |
| v1.6    | DeepEval AI evaluation                              |
| v2.0    | Playwright automation generation and ZIP export     |
| v2.1    | GitHub Actions and offline automation tests         |
| v2.2    | Requirement Analyzer and shared multiline parser    |

## Author

**Anshul Kamboj**

Senior QA Automation Engineer | SDET

9+ years of software quality assurance experience,
with expertise in Python, Playwright, Selenium,
API Testing, PyTest, CI/CD and AI-assisted QA.

GitHub: [Anshulkamboj](https://github.com/Anshulkamboj)

---

Built to bridge traditional QA automation and
Generative AI-powered quality engineering.
