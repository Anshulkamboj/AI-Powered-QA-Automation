import io
import json
import unittest
import zipfile

from test_case_generator import TestCase as QATestCase
from automation_generator import (
    AutomationScript,
    validate_python_code,
    validate_automation_script,
)

from automation_exporter import create_automation_zip


class AutomationTests(unittest.TestCase):

    def setUp(self):

        self.test_case = QATestCase(
            test_case_id="TC001",
            requirement_id="FR-01",
            title="Verify valid login",
            test_type="Positive",
            priority="High",
            preconditions="Login page is available",
            test_steps=[
                "Enter credentials",
                "Click Login",
            ],
            test_data="Fictional credentials",
            expected_result="Login successful",
        )

        self.script = AutomationScript(
            test_case_id="TC001",
            requirement_id="FR-01",
            page_object_code="""
class GeneratedPage:

    def __init__(self, page):
        self.page = page
""",
            test_code="""
from playwright.sync_api import expect
from page_object import GeneratedPage

def test_valid_login(page):
    # TC001 - FR-01
    login_page = GeneratedPage(page)
    expect(login_page.page.locator("#welcome")).to_be_visible()
""",
            assumptions=["Application URL must be configured"],
            required_locators=["#welcome"],
        )

    def create_result(self):

        return {
            "scripts": [self.script],
            "failures": [],
            "total": 1,
            "generated": 1,
            "failed": 0,
        }

    def test_valid_python_syntax(self):

        valid, _ = validate_python_code("def test_example():\n    pass")

        self.assertTrue(valid)

    def test_invalid_python_syntax(self):

        valid, _ = validate_python_code("def test_example(")

        self.assertFalse(valid)

    def test_valid_automation_script(self):

        result = validate_automation_script(
            self.script,
            self.test_case,
        )

        self.assertTrue(result["valid"])
        self.assertEqual(result["errors"], [])

    def test_test_case_id_mismatch(self):

        self.script.test_case_id = "TC999"

        result = validate_automation_script(
            self.script,
            self.test_case,
        )

        self.assertFalse(result["valid"])

        self.assertIn(
            "Test case ID mismatch",
            result["errors"],
        )

    def test_requirement_id_mismatch(self):

        self.script.requirement_id = "FR-99"

        result = validate_automation_script(
            self.script,
            self.test_case,
        )

        self.assertFalse(result["valid"])

        self.assertIn(
            "Requirement ID mismatch",
            result["errors"],
        )

    def test_missing_page_object(self):

        self.script.page_object_code = """
class InvalidPage:
    pass
"""

        result = validate_automation_script(
            self.script,
            self.test_case,
        )

        self.assertFalse(result["valid"])

        self.assertIn(
            "GeneratedPage class missing",
            result["errors"],
        )

    def test_missing_playwright_assertion(self):

        self.script.test_code = """
def test_valid_login(page):
    # TC001 - FR-01
    pass
"""

        result = validate_automation_script(
            self.script,
            self.test_case,
        )

        self.assertFalse(result["valid"])

        self.assertIn(
            "Playwright expect assertion missing",
            result["errors"],
        )

    def test_hardcoded_wait_detection(self):

        self.script.test_code += "\nimport time\n" "time.sleep(5)\n"

        result = validate_automation_script(
            self.script,
            self.test_case,
        )

        self.assertFalse(result["valid"])

        self.assertIn(
            "Hardcoded wait detected",
            result["errors"],
        )

    def test_zip_export(self):

        zip_data = create_automation_zip(self.create_result())

        with zipfile.ZipFile(io.BytesIO(zip_data)) as archive:

            files = archive.namelist()

            self.assertIn(
                "TC001/page_object.py",
                files,
            )

            self.assertIn(
                "TC001/test_tc001.py",
                files,
            )

            self.assertIn(
                "TC001/metadata.json",
                files,
            )

            self.assertIn(
                "generation_summary.json",
                files,
            )

            self.assertNotIn(".env", files)

    def test_zip_metadata(self):

        zip_data = create_automation_zip(self.create_result())

        with zipfile.ZipFile(io.BytesIO(zip_data)) as archive:

            metadata = json.loads(archive.read("TC001/metadata.json"))

            self.assertEqual(
                metadata["test_case_id"],
                "TC001",
            )

            self.assertEqual(
                metadata["requirement_id"],
                "FR-01",
            )

            self.assertEqual(
                metadata["execution_status"],
                "NOT_EXECUTED",
            )

    def test_zip_relative_import(self):

        zip_data = create_automation_zip(self.create_result())

        with zipfile.ZipFile(io.BytesIO(zip_data)) as archive:

            code = archive.read("TC001/test_tc001.py").decode("utf-8")

            self.assertIn(
                "from .page_object import GeneratedPage",
                code,
            )

    def test_empty_zip_rejection(self):

        with self.assertRaises(ValueError):

            create_automation_zip(
                {
                    "scripts": [],
                    "failures": [],
                    "total": 0,
                    "generated": 0,
                    "failed": 0,
                }
            )


if __name__ == "__main__":
    unittest.main()
