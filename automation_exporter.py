import io
import json
import re
import zipfile


def create_automation_zip(result):

    scripts = result["scripts"]

    if not scripts:
        raise ValueError("No automation scripts available.")

    buffer = io.BytesIO()
    used_ids = set()

    with zipfile.ZipFile(
        buffer,
        mode="w",
        compression=zipfile.ZIP_DEFLATED,
    ) as archive:

        for script in scripts:

            case_id = script.test_case_id

            if not re.fullmatch(r"[A-Za-z0-9_-]+", case_id):
                raise ValueError("Invalid test case ID.")

            if case_id.lower() in used_ids:
                raise ValueError("Duplicate test case ID.")

            used_ids.add(case_id.lower())

            folder = case_id

            archive.writestr(
                f"{folder}/__init__.py",
                "",
            )

            archive.writestr(
                f"{folder}/page_object.py",
                script.page_object_code,
            )

            test_code = re.sub(
                r"(?m)^from page_object import ",
                "from .page_object import ",
                script.test_code,
            )

            archive.writestr(
                f"{folder}/test_{case_id.lower()}.py",
                test_code,
            )

            metadata = {
                "test_case_id": case_id,
                "requirement_id": script.requirement_id,
                "assumptions": script.assumptions,
                "required_locators": script.required_locators,
                "static_validation": "PASSED",
                "execution_status": "NOT_EXECUTED",
            }

            archive.writestr(
                f"{folder}/metadata.json",
                json.dumps(metadata, indent=2),
            )

        summary = {
            "total": result["total"],
            "generated": result["generated"],
            "failed": result["failed"],
            "failures": result["failures"],
            "execution_status": "NOT_EXECUTED",
        }

        archive.writestr(
            "generation_summary.json",
            json.dumps(summary, indent=2),
        )

        archive.writestr(
            "requirements.txt",
            "playwright\npytest\npytest-playwright\n",
        )

        archive.writestr(
            ".env.example",
            "APP_URL=\nAPP_USERNAME=\nAPP_PASSWORD=\n",
        )

        archive.writestr(
            "EXECUTION_GUIDE.txt",
            (
                "AI-generated Playwright automation drafts\n"
                "=========================================\n\n"
                "These scripts have not been executed.\n"
                "Review all generated code before execution.\n"
                "Replace all placeholder locators.\n"
                "Verify assertions and test data.\n"
                "Configure environment variables securely.\n"
                "The .env.example file is a template only.\n"
                "Set variables in the shell before execution.\n\n"
                "After manual verification:\n"
                "pip install -r requirements.txt\n"
                "python -m playwright install chromium\n"
                "python -m pytest -v\n"
            ),
        )

    buffer.seek(0)

    return buffer.getvalue()
