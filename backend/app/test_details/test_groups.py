from typing import Literal

COMPLIANCE_RISK_FIELD = "compliance_risk"
COMPLIANCE_FIELD = "compliance"
COMPLIANCE_LABEL = "Compliance"

DATA_QUALITY_RISK_FIELD = "data_quality_risk"
DATA_QUALITY_FIELD = "data_quality"
DATA_QUALITY_LABEL = "Data Quality"

TEST_GORUPS_RISK_FIELDS = {
    COMPLIANCE_LABEL: COMPLIANCE_RISK_FIELD,
    DATA_QUALITY_LABEL: DATA_QUALITY_RISK_FIELD,
}

TestGroupRiskField = Literal["compliance_risk", "data_quality_risk"]
TestGroupField = Literal["compliance", "data_quality"]
TestGroupLabel = Literal["Compliance", "Data Quality"]

AnyTestGroup = str
"""We are using this to alias type as test group but
we are not imposing any limitation of the possible values."""
