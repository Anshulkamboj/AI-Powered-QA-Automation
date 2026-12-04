import unittest

from requirement_parser import (
    extract_requirements,
    extract_requirement_ids,
)

from test_case_regenerator import (
    extract_missing_requirements,
)


class RequirementParserTests(unittest.TestCase):

    def test_single_line_requirements(self):

        requirements = """
        FR-01: Valid login.
        FR-02: Invalid login.
        """

        self.assertEqual(
            extract_requirements(requirements),
            [
                "FR-01: Valid login.",
                "FR-02: Invalid login.",
            ],
        )

    def test_multiline_requirement(self):

        requirements = """
        FR-01: Password must contain
        at least 8 characters.
        """

        self.assertEqual(
            extract_requirements(requirements),
            ["FR-01: Password must contain " "at least 8 characters."],
        )

    def test_requirement_ids(self):

        requirements = """
        FR-01: Login.
        fr-02: Logout.
        FR-03: Session expiration.
        """

        self.assertEqual(
            extract_requirement_ids(requirements),
            {"FR-01", "FR-02", "FR-03"},
        )

    def test_empty_requirements(self):

        self.assertEqual(
            extract_requirements(""),
            [],
        )

        self.assertEqual(
            extract_requirement_ids(""),
            set(),
        )

    def test_ignore_preamble(self):

        requirements = """
        Login Module Requirements

        FR-01: Valid login.
        """

        self.assertEqual(
            extract_requirements(requirements),
            ["FR-01: Valid login."],
        )

    def test_missing_multiline_requirement(self):

        requirements = """
        FR-01: Valid login.
        FR-02: Session expires after
        30 minutes of inactivity.
        FR-03: Logout.
        """

        self.assertEqual(
            extract_missing_requirements(
                requirements,
                ["FR-02"],
            ),
            "FR-02: Session expires after " "30 minutes of inactivity.",
        )


if __name__ == "__main__":
    unittest.main()
