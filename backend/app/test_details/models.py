from typing import Self

from pydantic import BaseModel, model_validator

from .test_groups import AnyTestGroup
from .types import CountryCode, TestCode, TestProfile, TestProfileVersion


class DescribedValue(BaseModel):
    value: str | None = None
    description: str | None = None


class TestThresholdSet(BaseModel):
    low_score: DescribedValue
    medium_score: DescribedValue
    high_score: DescribedValue
    critical_score: DescribedValue


class TestCountryThresholdOverride(BaseModel):
    universal: TestThresholdSet | None = None
    cocoa: TestThresholdSet | None = None
    palm: TestThresholdSet | None = None
    coffee: TestThresholdSet | None = None
    rubber: TestThresholdSet | None = None
    soy: TestThresholdSet | None = None


class TestThresholdSetWithCountryOverride(BaseModel):
    universal: TestThresholdSet | None = None
    polygon: TestThresholdSet | None = None
    geopoint: TestThresholdSet | None = None
    countries: dict[CountryCode, TestCountryThresholdOverride] = {}

    @model_validator(mode="after")
    def check_any_threshold(self) -> Self:
        if (
            self.universal is None
            and self.polygon is None
            and self.geopoint is None
        ):
            raise ValueError(
                "Missing one of the threshold "
                "'universal', 'polygon' or 'geopoint'"
            )
        return self


class TestResolutionContent(BaseModel):
    title: str | None = None
    action: str | None = None
    owner: str | None = None
    steps: list[str] | None = None


class TestResolution(BaseModel):
    image_path: str | None = None
    correction: list[TestResolutionContent]
    prevention: list[TestResolutionContent]


GeospatialInput = str
AttributeInput = str
ThresholdSpecificity = str
TestDomain = str
MarkdownText = str
RiskClassification = str


class TestDetail(BaseModel):
    test_code: TestCode
    test_name: str
    test_group: AnyTestGroup
    geospatial_input: GeospatialInput | None
    attribute_input: list[AttributeInput] | None = None
    test_version: TestProfileVersion
    risk_classification: RiskClassification
    reference_data: str | None = None
    threshold_specificity: ThresholdSpecificity | None
    domain: TestDomain | None
    short_description: MarkdownText
    technical_details: MarkdownText | None
    background: MarkdownText | None
    exceptions: MarkdownText | None
    test_thresholds: TestThresholdSetWithCountryOverride
    resolution: TestResolution | None = None


class TestListing(BaseModel):
    test_code: TestCode
    test_name: str
    risk_classification: RiskClassification
    geospatial_input: GeospatialInput | None


class TestProfileAvailableVersions(BaseModel):
    test_profile: TestProfile
    versions: list[TestProfileVersion]


class TestDetailOptions(BaseModel):
    test_profiles: list[TestProfileAvailableVersions]
    test_groups: list[AnyTestGroup]


class ListTestDetailsParam(BaseModel):
    test_profile: TestProfile
    test_profile_version: TestProfileVersion
    test_group: str | None = None


class GetTestDetailParam(BaseModel):
    test_profile: TestProfile
    test_profile_version: TestProfileVersion
    test_code: TestCode
