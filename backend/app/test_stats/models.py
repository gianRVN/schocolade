from pydantic import BaseModel


class TestStatisticParams(BaseModel):
    offset: int = 0
    limit: int = 100

class TestStatistic(BaseModel):
    date: str
    test_code: str
    profile_version: str
    total_number_of_plots: int
    plots_with_critical_score: int | None = None
    plots_with_high_score: int | None = None
    plots_with_medium_score: int | None = None
    plots_with_low_score: int | None = None
    validated: bool = False

class TestStatisticResponse(BaseModel):
    data: list[TestStatistic]
    total: int
    offset: int
    limit: int