import asyncio
import collections.abc
import datetime
import functools
import importlib
import json
import pickle
import re
import time
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
from enum import Enum
from functools import wraps
from pathlib import Path
from typing import Any

import aiofiles
import openpyxl
import pandas
import sqlalchemy as sa
from fastapi import HTTPException
from procrastinate.jobs import Status
from pydantic import BaseModel, GetCoreSchemaHandler
from pydantic_core import CoreSchema, core_schema
from pyinstrument import Profiler
from sqlalchemy.engine.default import DefaultDialect
from sqlalchemy.orm import Query
from sqlalchemy.sql import Select
from sqlalchemy.sql.elements import ExpressionClauseList
from sqlalchemy.sql.sqltypes import DateTime, NullType, String
from zipstream import AioZipStream

from app.models import (
    AutocompleteParams,
    ReadFilterContains,
    ReadFilterEqual,
    ReadFilterRange,
    ReadFilterSearch,
)
from app.settings import settings


class ModelEnum(Enum):
    @classmethod
    def __get_pydantic_core_schema__(
        cls, source_type: Any, handler: GetCoreSchemaHandler
    ) -> CoreSchema:
        cls.lookup = {v: k for v, k in cls.__members__.items()}
        return core_schema.no_info_after_validator_function(
            cls.validate,
            core_schema.literal_schema(cls.lookup.keys()),  # type: ignore
        )

    def __repr__(self) -> str:
        return str.__repr__(self.name)

    @classmethod
    def validate(cls, value):
        try:
            return cls.lookup[value]  # type: ignore
        except KeyError:
            raise ValueError(
                f"Invalid value: {value}, try: {list(cls.lookup.keys())}"  # type: ignore
            )


def profile(func):
    """Profile function and save result in tests/profiled as html"""
    func_path = f"{func.__module__}_{func.__name__}"
    root_path = Path(settings.private_dir_path).parent
    func_path = Path(root_path, "tests", "profiled", func_path)
    func_path.mkdir(exist_ok=True, parents=True)

    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        profiler = Profiler()
        profiler.start()
        try:
            return func(*args, **kwargs)
        finally:
            took = time.time() - start
            profiler.stop()
            (func_path / f"{int(took)}.html").write_text(profiler.output_html())

    return wrapper


def _get_clause_column_types(clause):
    column_types = []
    for element in clause.get_children():
        if isinstance(element, sa.Column):
            column_types.append((element.name, element.type))
        elif isinstance(element, sa.sql.elements.BinaryExpression):
            if isinstance(element.left, sa.Column):
                column_types.append((element.left.name, element.left.type))
    return column_types


# "created_date" is from Dataset Filters
# "mapping_date" is from farmplot
DATETIME_FIELDS = ["created_date", "mapping_date"]


def build_filter(
    filter_params: list[
        ReadFilterEqual
        | ReadFilterRange
        | ReadFilterSearch
        | ReadFilterContains
    ],
    base_table: sa.Table,
    custom_mapping: dict[str, sa.Column | ExpressionClauseList] | None = None,
):
    # For the same field, the condition used is "OR"
    # for different field, the condition used is "AND"
    # i.e. (commodity = COCOA || commodity = COFFEE) && country = GH
    custom_mapping = custom_mapping or {}
    field_conditions = {}

    for f in filter_params:
        condition = True

        if f.field in custom_mapping:
            table_field = custom_mapping[f.field]
        elif f.field in base_table.c:
            table_field = base_table.c[f.field]
        else:
            continue

        if f.type == "equal":
            value = f.value
            if (
                isinstance(table_field, ExpressionClauseList)
                and value is not None
            ):
                if types := _get_clause_column_types(table_field):
                    # match only first type
                    _type = types[0][1]
                    if isinstance(_type, sa.Integer) and value:
                        value = int(value)
                    elif isinstance(_type, sa.String) and value:
                        value = str(value)
                    elif isinstance(_type, sa.Boolean) and value:
                        value = bool(value)
                    elif isinstance(_type, sa.Float) and value:
                        value = float(value)
                condition = table_field.params(value=value)
            else:
                if (
                    isinstance(table_field.type, sa.Integer)
                    and value is not None
                ):
                    value = int(value)
                if f.is_not:
                    condition = table_field != value
                else:
                    condition = table_field == value
        elif f.type == "range":
            if f.field in DATETIME_FIELDS:
                # Remove TZ since "created_date" is offset-naive datetime
                if f.from_value:
                    condition = sa.and_(
                        condition,
                        table_field >= f.from_value.replace(tzinfo=None),
                    )
                if f.to_value:
                    condition = sa.and_(
                        condition,
                        table_field
                        <= (
                            f.to_value.replace(tzinfo=None)
                            + timedelta(hours=23, minutes=59, seconds=59)
                        ),
                    )
            else:
                # This part is added in case we might add another fields
                # other than date in type = range
                if f.from_value is not None:
                    from_value = f.from_value
                    if isinstance(table_field.type, sa.Integer):
                        from_value = int(from_value)
                    condition = sa.and_(condition, table_field >= from_value)
                if f.to_value is not None:
                    to_value = f.to_value
                    if isinstance(table_field.type, sa.Integer):
                        to_value = int(to_value)
                    condition = sa.and_(condition, table_field <= to_value)
        elif f.type == "search":
            condition = table_field.ilike(f"%{f.value}%")
        elif f.type == "contains":
            value = f.value
            if isinstance(table_field.type.item_type, sa.Integer) and value:
                value = int(value)
            condition = table_field.any(value)

        # Need to handle filter with is_not differently
        field_key = (
            f.field if f.type != "equal" else f"{f.field}_{str(f.is_not)}"
        )

        if field_key in field_conditions:
            # Filter with is_not are joint with "AND" instead of "OR"
            if f.type == "equal" and f.is_not:
                field_conditions[field_key] = sa.and_(
                    field_conditions[field_key], condition
                )
            else:
                field_conditions[field_key] = sa.or_(
                    field_conditions[field_key], condition
                )
        else:
            field_conditions[field_key] = condition

    return sa.and_(sa.true(), *field_conditions.values())


def build_order_by(
    order_by_list: list[str],
    base_table: sa.Table,
    custom_mapping: dict[str, sa.Column] | None = None,
):
    fields_to_order = []
    custom_mapping = custom_mapping or {}
    for field in order_by_list:
        # Sortation key that starts with "-" is descending
        # E.g: "-email", sort descending by email
        is_desc = field.startswith("-")
        field = field[1:] if is_desc else field

        if field in base_table.c:
            table_field = base_table.c[field]
        elif field in custom_mapping:
            table_field = custom_mapping[field]
        else:
            continue

        if is_desc:
            fields_to_order.append(sa.desc(table_field))
        else:
            fields_to_order.append(sa.asc(table_field))

    return fields_to_order


def build_autocomplete(
    params: AutocompleteParams,
    base_table: sa.Table,
    custom_mapping: dict[str, sa.Column] | None = None,
    custom_condition: bool = True,
):
    custom_mapping = custom_mapping or {}
    if not params.value.strip():
        raise HTTPException(status_code=422, detail="Value must not be empty")
    if params.field not in base_table.c and params.field not in custom_mapping:
        raise HTTPException(status_code=422, detail="Invalid field")

    if params.field in base_table.c:
        table_field = base_table.c[params.field]
    else:
        table_field = custom_mapping[params.field]

    query = (
        sa.select(sa.distinct(table_field))
        .where(table_field.ilike(f"%{params.value}%"))
        .where(custom_condition)
        .limit(params.limit)
    )

    return query


def generate_xlsx(df, sheet_name, file_path):
    writer = pandas.ExcelWriter(str(file_path), engine="openpyxl")

    # Get workbook and create sheet if not exists
    workbook = writer.book
    if sheet_name not in workbook.sheetnames:
        workbook.create_sheet(title=sheet_name)
    worksheet = workbook[sheet_name]

    # Write DataFrame to the worksheet
    df.to_excel(writer, sheet_name=sheet_name, index=False)

    # Auto-adjust column widths
    for col in worksheet.columns:
        max_length = max(len(str(cell.value)) for cell in col)
        worksheet.column_dimensions[col[0].column_letter].width = max_length + 2

    # Align data in the middle of each cell
    alignment = openpyxl.styles.Alignment(horizontal="center")  # type: ignore
    for row in worksheet.iter_rows():
        for cell in row:
            cell.alignment = alignment

    # Save and close the writer
    workbook.save(file_path)
    writer.close()


async def zip_files(file_paths, output_path):
    """Zip multiple files into one archive asynchronously.
    see: https://github.com/kbbdy/zipstream/tree/master for details
    """
    # @TODO: implement progress reporting
    files = [
        {
            "file": Path(settings.uploads_dir_path, path),
            "compression": "deflate",
        }
        for path in file_paths
    ]
    azip = AioZipStream(files, chunksize=1024 * 3)
    async with aiofiles.open(output_path, mode="wb") as zipf:
        async for chunk in azip.stream():
            await zipf.write(chunk)


def read_pickle(file_path: Path | str) -> Any:
    file_path = Path(file_path)
    with file_path.open("rb") as f:
        data = pickle.load(f)
    return data


def write_pickle(file_path: Path | str, obj: Any):
    file_path = Path(file_path)
    with file_path.open("wb") as f:
        pickle.dump(obj, f)


async def compare_dicts(a: dict, b: dict) -> tuple[dict, dict]:
    """Compare two dictionaries and return added and removed elements.

    param a: First dictionary
    param b: Second dictionary
    return: Tuple of added and removed elements

    example:
    a = {"a": 1, "b": 2, "c": 3}
    b = {"a": 1, "c": 3, "d": 4}
    added, removed = await compare_dicts(a, b)
    """

    async def _removed(x, y):
        removed = {}
        for key in x:
            if key not in y:
                # Key was removed in Y
                removed[key] = x[key]
            elif isinstance(x[key], dict) and isinstance(y.get(key), dict):
                # Both are dictionaries, recurse
                nested_removed = await _removed(x[key], y[key])
                if nested_removed:
                    removed[key] = nested_removed
            elif isinstance(x[key], list) and isinstance(y.get(key), list):
                # Both are lists, find removed elements
                removed_elements = [
                    item for item in x[key] if item not in y[key]
                ]
                if removed_elements:
                    removed[key] = removed_elements
            elif x[key] != y.get(key):
                # Different values, key was removed/changed
                removed[key] = x[key]
        return removed

    async def _added(x, y):
        added = {}
        for key in y:
            if key not in x:
                # Key was added in Y
                added[key] = y[key]
            elif isinstance(x.get(key), dict) and isinstance(y[key], dict):
                # Both are dictionaries, recurse
                nested_added = await _added(x[key], y[key])
                if nested_added:
                    added[key] = nested_added
            elif isinstance(x.get(key), list) and isinstance(y[key], list):
                # Both are lists, find added elements
                added_elements = [item for item in y[key] if item not in x[key]]
                if added_elements:
                    added[key] = added_elements
            elif y[key] != x.get(key):
                # Different values, key was added/changed
                added[key] = y[key]
        return added

    return await asyncio.gather(_added(a, b), _removed(a, b))


async def run_in_process(fn, *args, **kwargs):
    import functools

    import app

    fn = functools.partial(fn, *args, **kwargs)

    if not app.app_executor:
        app.app_executor = ProcessPoolExecutor(
            max_workers=settings.process_pool_size,
        )

    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()

    try:
        return await loop.run_in_executor(app.app_executor, fn)
    except pickle.PicklingError as exc:
        if settings.env == "test":
            return fn()
        else:
            raise exc


def import_class(fully_qualified_class_name: str):
    module_path, class_name = fully_qualified_class_name.rsplit(".", 1)
    module = importlib.import_module(module_path)
    return getattr(module, class_name)


def slugify(value, allow_unicode=False):
    """
    Convert to ASCII if 'allow_unicode' is False. Convert spaces or repeated
    dashes to single dashes. Remove characters that aren't alphanumerics,
    underscores, or hyphens. Convert to lowercase. Also strip leading and
    trailing whitespace, dashes, and underscores.
    (source from Django)
    """
    value = str(value)
    if allow_unicode:
        value = unicodedata.normalize("NFKC", value)
    else:
        value = (
            unicodedata.normalize("NFKD", value)
            .encode("ascii", "ignore")
            .decode("ascii")
        )
    value = re.sub(r"[^\w\s-]", "", value.lower())
    return re.sub(r"[-\s]+", "-", value).strip("-_")


def encode(obj):
    if isinstance(obj, Enum):
        return {
            "$enum$": f"{obj.__class__.__module__}.{obj.__class__.__name__}",
            "name": obj.name,
        }

    if isinstance(obj, datetime.datetime):
        return {
            "$datetime$": obj.isoformat(),
        }

    if isinstance(obj, datetime.date):
        return {
            "$date$": obj.isoformat(),
        }

    if isinstance(obj, datetime.time):
        return {
            "$time$": obj.isoformat(),
        }

    if isinstance(obj, set):
        return {
            "$set$": list(obj),
        }

    if isinstance(obj, BaseModel):
        return {
            "$pydantic_model$": (
                f"{obj.__class__.__module__}.{obj.__class__.__name__}"
            ),
            "data": obj.model_dump(),
        }

    return obj


def decode(data):
    if isinstance(data, dict) and "$datetime$" in data:
        return datetime.datetime.fromisoformat(data["$datetime$"])

    if isinstance(data, dict) and "$date$" in data:
        return datetime.date.fromisoformat(data["$date$"])

    if isinstance(data, dict) and "$time$" in data:
        return datetime.time.fromisoformat(data["$time$"])

    if isinstance(data, dict) and "$set$" in data:
        return set(data["$set$"])

    if isinstance(data, dict) and "$enum$" in data:
        cls = import_class(data["$enum$"])
        return cls[data["name"]]

    if isinstance(data, dict) and "$pydantic_model$" in data:
        cls = import_class(data["$pydantic_model$"])
        return cls(**data["data"])

    return data


json_dumps = functools.partial(json.dumps, default=encode)
json_loads = functools.partial(json.loads, object_hook=decode)


async def wait_on_procrastinate_task(task_id, timeout=10):
    """Wait for a procrastinate task to complete (timeout in seconds)"""
    from app.procrastinate import tasks_queue

    async with asyncio.timeout(timeout):  # type: ignore
        while True:
            task_status = await tasks_queue.job_manager.get_job_status_async(
                task_id
            )
            if task_status in (
                Status.SUCCEEDED,
                Status.FAILED,
                Status.ABORTED,
                Status.CANCELLED,
            ):
                return task_status
            await asyncio.sleep(0.1)


def deep_update(d, u):
    for k, v in u.items():
        if isinstance(v, collections.abc.Mapping):
            d[k] = deep_update(d.get(k, {}), v)
        else:
            d[k] = v
    return d


def compiled_query(statement: Select | Query) -> str:
    """Function will return the compiled
    query (as a string) with literal binds.
    """

    class StringLiteral(String):
        """Teach SA how to literalize various things."""

        def literal_processor(self, dialect):
            super_processor = super(StringLiteral, self).literal_processor(
                dialect
            )

            def process(value):
                if isinstance(value, int):
                    return str(value)
                if not isinstance(value, str):
                    value = str(value)
                result = super_processor(value)
                if isinstance(result, bytes):
                    result = result.decode()
                return result

            return process

    class LiteralDialect(DefaultDialect):
        colspecs = {
            # prevent various encoding explosions
            String: StringLiteral,
            # teach SA about how to literalize a datetime
            DateTime: StringLiteral,
            # don't format py2 long integers to NULL
            NullType: StringLiteral,
        }

    if isinstance(statement, Query):
        statement = statement.statement
    return statement.compile(
        dialect=LiteralDialect(),
        compile_kwargs={"literal_binds": True},
    ).string
