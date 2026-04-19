export type ProfileVersions = {
  test_profile: string;
  versions: string[];
};
export type TestDetailOptions = {
  test_profiles: ProfileVersions[];
  test_groups: string[];
};

export type TestListing = {
  test_code: string;
  test_name: string;
  risk_classification: string;
  geospatial_input: string | null;
};

export type DescribedValue = {
  value: string | null;
  description: string | null;
};

export type TestRiskScore = {
  low_score: DescribedValue;
  medium_score: DescribedValue;
  high_score: DescribedValue;
  critical_score: DescribedValue;
};

export type TestResolutionContent = {
  title: string | null;
  action: string | null;
  owner: string | null;
  steps: string[] | null;
};

export type TestResolution = {
  image_path: string | null;
  correction: TestResolutionContent[];
  prevention: TestResolutionContent[];
};

export type TestDetail = {
  test_code: string;
  test_name: string;
  test_group: string;
  geospatial_input: string | null;
  attribute_input: string[] | null;
  test_version: string;
  risk_classification: string;
  reference_data: string | null;
  threshold_specificity: string | null;
  domain: string | null;
  short_description: string;
  technical_details: string | null;
  background: string | null;
  exceptions: string | null;
  test_thresholds: {
    universal: TestRiskScore | null;
    polygon: TestRiskScore | null;
    geopoint: TestRiskScore | null;
    countries: Record<string, TestRiskScore>;
  };
  resolution: TestResolution | null;
};

export type ListTestDetailsParam = {
  test_profile: string;
  test_profile_version: string;
  test_group?: string | null;
};

export type GetTestDetailParam = {
  test_profile: string;
  test_profile_version: string;
  test_code: string;
};
