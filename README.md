# AI-Powered QA Automation Framework

![Python](https://img.shields.io/badge/Python-3.11-blue)
![LangChain](https://img.shields.io/badge/LangChain-LLM-green)
![Gemini](https://img.shields.io/badge/Google-Gemini-blue)
![Jira](https://img.shields.io/badge/Jira-REST_API-blue)
![Google Sheets](https://img.shields.io/badge/Google-Sheets-green)
![Version](https://img.shields.io/badge/Version-1.0-orange)

## Project Overview

An AI-powered QA automation framework that automatically generates structured software test cases from Jira requirements using Generative AI and exports them to Google Sheets.

The framework aims to reduce manual test design effort, improve requirement traceability, and accelerate the software testing lifecycle.

## Key Features

- Dynamic requirements extraction using Jira REST API.
- AI-powered test case generation using LangChain and Google Gemini.
- Positive, negative, boundary value, and edge case generation.
- Requirement-to-test-case traceability.
- Structured output validation using Pydantic.
- Automated test case export to Google Sheets.
- Batch processing for spreadsheet updates.
- Modular and reusable Python architecture.
- Secure credential management using environment variables.
- End-to-end execution through a command-line interface.

## System Architecture

```mermaid
flowchart TD
    A[User Enters Jira Issue ID] --> B[Jira REST API]
    B --> C[Requirements Extraction]
    C --> D[LangChain Prompt Template]
    D --> E[Google Gemini LLM]
    E --> F[Pydantic Structured Output]
    F --> G[Generated Test Cases]
    G --> H[Google Sheets API]
    H --> I[Test Case Repository]
```

## Technology Stack

| Technology                   | Purpose                      |
| ---------------------------- | ---------------------------- |
| Python 3.11                  | Core application development |
| LangChain                    | LLM orchestration            |
| Google Gemini 3.5 Flash Lite | Generative AI                |
| LCEL                         | Chain composition            |
| Pydantic                     | Structured output validation |
| Jira REST API                | Requirements extraction      |
| Google Sheets API            | Test case management         |
| Google Drive API             | Spreadsheet discovery        |
| gspread                      | Spreadsheet automation       |
| Requests                     | REST API communication       |
| Python-dotenv                | Environment configuration    |
| Google Service Account       | Authentication               |

## Project Structure

```text
AI-Powered-QA-Automation/
├── jira_client.py
├── test_case_generator.py
├── google_sheets_client.py
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

Clone this repository using the HTTPS URL available under the GitHub Code button.

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

```env
JIRA_BASE_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your-jira-api-token
GOOGLE_API_KEY=your-gemini-api-key
```

### 5. Configure Google Sheets

- Create a Google Cloud project.
- Enable Google Sheets API and Google Drive API.
- Create a Google service account.
- Generate a JSON credentials file.
- Rename the file to `credentials.json`.
- Place it in the project root directory.
- Create a spreadsheet named `AI Generated Test Cases`.
- Rename the worksheet to `Test Cases`.
- Share the spreadsheet with the service account using Editor permission.

## Execution

Run the application:

```bash
python main.py
```

Enter a valid Jira issue ID:

```text
Enter Jira Issue ID: SCRUM-5
```

The framework automatically retrieves the requirements, generates test cases, and exports them to Google Sheets.

## Sample Execution

```text
============================================================
AI POWERED QA AUTOMATION
============================================================
Enter Jira Issue ID: SCRUM-5

[1/3] Fetching Jira requirements...
Generating test cases...

[2/3] Generated 24 test cases.

[3/3] Exporting to Google Sheets...
24 test cases exported successfully!

Workflow completed successfully!
```

## Generated Test Case Fields

| Field            | Description                          |
| ---------------- | ------------------------------------ |
| Jira Issue ID    | Source Jira issue                    |
| Test Case ID     | Test case identifier                 |
| Requirement ID   | Requirement traceability             |
| Test Case Title  | Scenario description                 |
| Test Type        | Positive, Negative, Boundary or Edge |
| Priority         | High, Medium or Low                  |
| Preconditions    | Required initial conditions          |
| Test Steps       | Sequential execution steps           |
| Test Data        | Input data                           |
| Expected Result  | Expected application behavior        |
| Execution Status | Initial test execution status        |

## Security

- API credentials are stored in environment variables.
- Google service account credentials are excluded from version control.
- Sensitive configuration files are protected using `.gitignore`.
- Placeholder credentials are provided through `.env.example`.
- Users must configure their own Jira and Google accounts.

## Current Limitations

- AI-generated test cases require QA review.
- Repeated executions may append duplicate test cases.
- Generated test case counts may vary between executions.
- LLM availability and API quotas may affect execution.
- Automated requirement coverage evaluation is not yet implemented.

## Future Enhancements

- [ ] Automated requirement coverage validation
- [ ] Duplicate test case detection
- [ ] AI hallucination detection
- [ ] LangGraph workflow orchestration
- [ ] AI agent-based test case review
- [ ] Streamlit chat interface
- [ ] LangSmith tracing and monitoring
- [ ] DeepEval integration
- [ ] AI-powered Playwright test script generation
- [ ] CI/CD integration using GitHub Actions

## Version 1.1 — Intelligent Test Case Validation and Self-Correction

### New Features

- Multi-provider LLM architecture using Groq and Google Gemini.
- Pydantic-based structured test case generation.
- Automatic duplicate detection.
- Functional requirement traceability and coverage validation.
- Invalid requirement ID detection.
- Automatic regeneration of missing test cases.
- Maximum two regeneration attempts.
- Automated quality gate before Google Sheets export.
- CI/CD-compatible execution exit codes.

### Verified Execution Results

| Metric                          |     Result |
| ------------------------------- | ---------: |
| Functional requirements         |         15 |
| Initial test cases              |         13 |
| Initial requirement ID coverage |     53.33% |
| Additional generated test cases |         21 |
| Final test cases                |         34 |
| Final requirement ID coverage   |       100% |
| Duplicate findings              |          0 |
| Invalid requirement IDs         |          0 |
| Regeneration attempts           |          1 |
| Quality gate                    |     PASSED |
| Google Sheets export            | SUCCESSFUL |

### Current Limitations

- Requirement ID coverage does not guarantee semantic correctness.
- Cross-provider fallback and regeneration unit testing require further verification.

### Next Release — v1.2

LangGraph-based agentic workflow orchestration.
