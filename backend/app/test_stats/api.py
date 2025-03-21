import json
from fastapi import APIRouter
from .models import TestStatistic

router = APIRouter(tags=["test-statistics"])


@router.post("/test_statistics", response_model=list[TestStatistic])
async def test_statistics():
    with open('/opt/app/test_stats/test_results.json', 'r') as f:
        return json.load(f)