from http.client import HTTPException
import json
from fastapi import APIRouter
from .models import TestStatistic, TestStatisticParams, TestStatisticResponse

router = APIRouter(tags=["test-statistics"])




@router.post("/test_statistics", response_model=TestStatisticResponse)
async def test_statistics(params: TestStatisticParams = None):
    if params is None:
        params = TestStatisticParams()
    if params.limit > 1000:
        raise HTTPException(status_code=422, detail="Limit must be less than 1000")
    
    with open('/opt/app/test_stats/test_results.json', 'r') as f:
        data: list[TestStatistic] = json.load(f)
    return {
        "data": data[params.offset:params.offset+params.limit],
        "total": len(data),
        "offset": params.offset,
        "limit": params.limit
    }