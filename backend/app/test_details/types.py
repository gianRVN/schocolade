import re
from typing import Annotated, Literal, NamedTuple

from pydantic import (
    BeforeValidator,
    WithJsonSchema,
)

TestCode = Annotated[
    str,
    WithJsonSchema({"examples": ["DEF04", "GET01"]}),
    BeforeValidator(str.upper),
]
"""
The code for individual tests.
Example: `DEF04`
"""

TEST_CODE_PATTERN = re.compile(r"\w{3}\d{2}")


def is_test_code(name: str) -> bool:
    return TEST_CODE_PATTERN.fullmatch(name) is not None


LowercaseTestCode = Annotated[
    str,
    WithJsonSchema({"examples": ["def04", "get01"]}),
    BeforeValidator(str.lower),
]
"""
The code for individual tests.
Example: `def04`
"""

TestProfile = Annotated[Literal["EUDR"], BeforeValidator(str.upper)]
"""The test profile supplied by our methodology team."""


_TEST_PROFILE_VERSION_SEPARATOR = "."
_TEST_PROFILE_VERSION_SEGMENTS_COUNT = 2

TestProfileVersion = Annotated[
    str, WithJsonSchema({"examples": ["1.04", "1.00"]})
]
"""
Test profile version, for selecting refdata.
Using minor and minor version with 2 digits for minor version.
Example: `1.00`, `1.04`
"""


class TestProfileVersionNumeric(NamedTuple):
    """
    Test profile separated into major and minor version.
    """

    major: int
    minor: int

    @staticmethod
    def parse(value: TestProfileVersion) -> "TestProfileVersionNumeric":
        try:
            split_str = value.split(_TEST_PROFILE_VERSION_SEPARATOR)
            if len(split_str) != _TEST_PROFILE_VERSION_SEGMENTS_COUNT:
                raise ValueError(
                    f"Invalid number of segments: {len(split_str)}, "
                    f"expected {_TEST_PROFILE_VERSION_SEGMENTS_COUNT}"
                )
            values = TestProfileVersionNumeric(
                *(int(part) for part in split_str)
            )
        except AttributeError as exc:
            raise TypeError("Not a valid TestProfileVersion string") from exc
        return values

    @staticmethod
    def parse_or_none(
        value: TestProfileVersion | None,
    ) -> "TestProfileVersionNumeric | None":
        if value is None:
            return None
        try:
            return TestProfileVersionNumeric.parse(value)
        except (ValueError, TypeError):
            return None

    def __str__(self) -> TestProfileVersion:
        return f"{self.major}.{self.minor:02}"


CountryCode = Annotated[str, WithJsonSchema({"examples": ["CI", "ID"]})]
"""
The 2 letters iso code for a country.
"""
