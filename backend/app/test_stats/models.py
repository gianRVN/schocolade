from pydantic import BaseModel


class TestStatistic(BaseModel):
    date: str
    test_code: str
    profile_version: str
    total_number_of_plots: int
    plots_with_critical_score: int | None = None
    plots_with_high_score: int | None = None
    plots_with_medium_score: int | None = None
    plots_with_low_score: int | None = None
    verified: bool = False