import unittest
from types import SimpleNamespace

from test_case_validator import (
    detect_duplicate_test_cases,
    validate_requirement_coverage,
)


def create_test_case(tc_id, req_id, title):
    return SimpleNamespace(
        test_case_id=tc_id,
        requirement_id=req_id,
        title=title,
        preconditions="Login page is open",
        test_steps=["Enter credentials", "Click Login"],
        test_data="Test credentials",
        expected_result="Verify login result",
    )


class TestCaseValidatorTests(unittest.TestCase):

    def setUp(self):
        self.requirements = """
        FR-01: Display login page.
        FR-02: Login with valid credentials.
        FR-03: Redirect to dashboard.
        """

    def test_duplicate_id(self):
        cases = [
            create_test_case("TC001", "FR-01", "Test A"),
            create_test_case("TC001", "FR-02", "Test B"),
        ]

        result = detect_duplicate_test_cases(cases)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["reason"], "Duplicate test case ID")

    def test_duplicate_scenario(self):
        cases = [
            create_test_case("TC001", "FR-01", "Test Login"),
            create_test_case("TC002", "FR-01", "Test Login"),
        ]

        result = detect_duplicate_test_cases(cases)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["reason"], "Duplicate test scenario")

    def test_missing_requirement(self):
        cases = [
            create_test_case("TC001", "FR-01", "Test A"),
            create_test_case("TC002", "FR-02", "Test B"),
        ]

        result = validate_requirement_coverage(self.requirements, cases)

        self.assertEqual(result["missing_ids"], ["FR-03"])
        self.assertEqual(result["coverage_percentage"], 66.67)

    def test_invalid_requirement(self):
        cases = [create_test_case("TC001", "FR-99", "Test A")]

        result = validate_requirement_coverage(self.requirements, cases)

        self.assertEqual(result["invalid_ids"], ["FR-99"])

    def test_unmapped_test_case(self):
        cases = [create_test_case("TC001", "", "Test A")]

        result = validate_requirement_coverage(self.requirements, cases)

        self.assertEqual(result["unmapped_test_cases"], ["TC001"])

    def test_complete_coverage(self):
        cases = [
            create_test_case("TC001", "FR-01", "Test A"),
            create_test_case("TC002", "FR-02", "Test B"),
            create_test_case("TC003", "FR-03", "Test C"),
        ]

        result = validate_requirement_coverage(self.requirements, cases)

        self.assertEqual(result["coverage_percentage"], 100)
        self.assertEqual(result["missing_ids"], [])


if __name__ == "__main__":
    unittest.main()
