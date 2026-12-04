import re


def extract_requirements(requirements: str) -> list[str]:
    """Extract complete single-line and multiline requirements."""

    pattern = r"^[ \t]*FR-\d+[ \t]*:.*?" r"(?=^[ \t]*FR-\d+[ \t]*:|\Z)"

    return [
        " ".join(match.group().split())
        for match in re.finditer(
            pattern,
            requirements,
            flags=re.MULTILINE | re.DOTALL | re.IGNORECASE,
        )
    ]


def extract_requirement_ids(requirements: str) -> set[str]:
    """Extract unique functional requirement IDs."""

    return {
        re.match(
            r"FR-\d+",
            requirement,
            re.IGNORECASE,
        )
        .group()
        .upper()
        for requirement in extract_requirements(requirements)
    }
