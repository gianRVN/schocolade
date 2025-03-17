"""
This file consists of global models
"""

from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, field_serializer

ResourceParamItem = dict[str, list[str | dict[str, str]]]
ResourceParam = list[ResourceParamItem] | None
ModuleParam = dict[str, ResourceParam]
AccessParam = dict[str, ModuleParam]


class ReadFilterEqual(BaseModel):
    type: Literal["equal"]
    is_not: bool = False
    field: str
    value: str | bool | int | None


class ReadFilterRange(BaseModel):
    type: Literal["range"]
    field: str
    from_value: datetime | int | None
    to_value: datetime | int | None


class ReadFilterSearch(BaseModel):
    type: Literal["search"]
    field: str
    value: str


class ReadFilterContains(BaseModel):
    type: Literal["contains"]
    field: str
    value: int | str | bool | float | None


class AutocompleteParams(BaseModel):
    field: str
    value: str
    limit: int


class LabelValue(BaseModel):
    label: str
    value: str | int


class StatusSerializerMixin:
    @field_serializer("status", "invite_status", check_fields=False)
    def serialize_status(self, status: Enum | None, _):
        return status.name if status else None
