from fastapi import APIRouter, Body, Depends, HTTPException

from app.test_details.models import GetTestDetailParam, ListTestDetailsParam

from .details_loader import default_loader
from .models import TestDetail, TestDetailOptions, TestListing

router = APIRouter(tags=["test-detail"])


@router.post("/test_detail/options", response_model=TestDetailOptions)
async def test_details_options():
    return TestDetailOptions(
        test_profiles=default_loader.available_test_profiles,
        test_groups=default_loader.available_test_groups,
    )


@router.post("/test_detail/list", response_model=list[TestListing])
async def list_test_details(
    param: ListTestDetailsParam = Body(...),
):
    details = default_loader.list_details(
        param.test_profile, param.test_profile_version
    )
    if param.test_group is not None:
        details = list(
            filter(lambda d: d.test_group == param.test_group, details)
        )
    return details


@router.post("/test_detail/read", response_model=TestDetail)
async def get_test_detail(
    param: GetTestDetailParam = Body(...),
):
    details = default_loader.get_detail(
        param.test_profile, param.test_profile_version, param.test_code
    )
    if details is None:
        raise HTTPException(status_code=404, detail="Test detail not found")
    return details
