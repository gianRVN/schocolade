import asyncio
import inspect
import logging
import logging.handlers
import time
from collections.abc import Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from functools import partial, wraps
from typing import Any, Callable, ContextManager, ParamSpec, TypeVar


def create_args_kwargs_collate_func(func):
    """Collate between positional args, kwargs and default into a single dict.
    Allow us to get the exact parameters used."""
    signature = inspect.signature(func)
    params = signature.parameters
    defaults = {
        name: param.default
        for name, param in params.items()
        if param.default != inspect.Parameter.empty
    }

    def collate(args, kwargs) -> dict:
        return {
            **defaults,
            **kwargs,
            **{param: arg for param, arg in zip(params, args)},
        }

    return collate


P = ParamSpec("P")
R = TypeVar("R")


@contextmanager
def append_to_context(
    context_var: ContextVar[dict],
    data: dict,
):
    prev_data = context_var.get({})
    new_data = {**prev_data, **data}
    token = context_var.set(new_data)
    try:
        yield
    finally:
        context_var.reset(token)


FieldsExtractor = Callable[[dict[str, Any]], dict[str, Any]]
"""Extract relevant fields from function input params. Note that this params
contains all args, kwargs and defaults."""


# The following allows for simple resolver using pairs of str or str+func
ContextFieldName = str
"""Name of the field in the context."""
ContextFieldResolver = Callable[[dict[str, Any]], Any]
"""Resolve using custom function."""
NormalizedContextFieldResolverMapping = tuple[
    ContextFieldName, ContextFieldResolver
]
"""Pair of context field and functions to populate each field using kwargs."""
KwargsParamName = str
"""Resolve via selecting a param from kwargs without custom function."""
ContextFieldTarget = KwargsParamName | ContextFieldResolver
"""The value to put into the context."""
ExtractedFieldMapping = (
    tuple[ContextFieldName, ContextFieldTarget] | ContextFieldName
)
"""
The parameter name to be mapped into the context field name.
A single string will be interpreted as the same name for both.
If the 2nd value is a function, it will be invoked using kwargs and stored
using the context field name.
"""


def _default_resolver(param_name: str, kwargs: dict[str, Any]) -> Any:
    return kwargs.get(param_name, None)


def _make_default_resolver(source: ContextFieldTarget) -> ContextFieldResolver:
    if isinstance(source, str):
        return partial(_default_resolver, source)
    return source


def _normalize_parameter_data_mapping(
    parameter_data_mapping: Sequence[ExtractedFieldMapping],
) -> Sequence[NormalizedContextFieldResolverMapping]:
    pairs = tuple(
        (field if isinstance(field, tuple) else (field, field))
        for field in parameter_data_mapping
    )

    return tuple(
        (dest_name, _make_default_resolver(src_name))
        for dest_name, src_name in pairs
    )


def create_default_fields_extractor(
    parameter_data_mapping: Sequence[ExtractedFieldMapping] = (),
) -> FieldsExtractor:
    """Accepts a list of keys and select all values in the input kwargs."""
    parameter_data_mapping = _normalize_parameter_data_mapping(
        parameter_data_mapping
    )

    def extractor(params: dict[str, Any]) -> dict[str, Any]:
        return {
            dest_name: resolver(params)
            for dest_name, resolver in parameter_data_mapping
        }

    return extractor


def create_decorator(
    vars_context_manager: Callable[[dict[str, Any]], ContextManager],
):
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        collate = create_args_kwargs_collate_func(func)

        if asyncio.iscoroutinefunction(func):

            @wraps(func)
            async def wrapper(*args, **kwargs):
                with vars_context_manager(collate(args, kwargs)):
                    return await func(*args, **kwargs)
        elif inspect.isasyncgenfunction(func):

            @wraps(func)
            async def wrapper(*args, **kwargs):
                with vars_context_manager(collate(args, kwargs)):
                    async for val in func(*args, **kwargs):
                        yield val
        elif inspect.isgeneratorfunction(func):

            @wraps(func)
            def wrapper(*args, **kwargs):
                with vars_context_manager(collate(args, kwargs)):
                    yield from func(*args, **kwargs)
        else:

            @wraps(func)
            def wrapper(*args, **kwargs):
                with vars_context_manager(collate(args, kwargs)):
                    return func(*args, **kwargs)

        return wrapper

    return decorator


def use_params_for_context(
    context_var: ContextVar[dict],
    fields: Sequence[ExtractedFieldMapping] | FieldsExtractor = (),
):
    """Decorator to use params to populate context variable.
    Note that subsequent call to this decorator will update instead of
    replace previous context variable similar to `dict.update`."""
    if callable(fields):
        fields_extractor = fields
    else:
        fields_extractor = create_default_fields_extractor(fields)

    @contextmanager
    def vars_context_manager(params: dict):
        with append_to_context(
            context_var,
            fields_extractor(params),
        ):
            yield

    return create_decorator(vars_context_manager)


# Global context to be shared between all loggers.
_context_var: ContextVar[dict] = ContextVar("logging_context")


EXTRA_FIELD = "extra"


class ContextualLogger(logging.LoggerAdapter):
    """Use context var to propagate extra between subsequent calls."""

    def __init__(
        self,
        logger: logging.Logger,
        extra: dict | None = None,
        context: ContextVar[dict] | None = None,
    ):
        super().__init__(logger, extra or {})
        self._context = context or _context_var

    @property
    def context(self) -> ContextVar:
        return self._context

    def process(self, msg, kwargs):
        context_extra = self._context.get({})
        extra = dict(self.extra)
        extra.update(kwargs.get(EXTRA_FIELD, {}))
        extra.update(context_extra)
        kwargs[EXTRA_FIELD] = extra
        return msg, kwargs

    def use_params_for_context(
        self,
        fields: Sequence[ExtractedFieldMapping] | FieldsExtractor = (),
    ):
        """Decorator to use params to populate context variable.
        All log calls will use the context variable to populate the
        extra field.
        Note that subsequent call to this decorator will update instead of
        replace previous context variable similar to `dict.update`."""
        return use_params_for_context(self.context, fields)

    @contextmanager
    def append_to_context(self, extra: dict):
        """Append extra for specific context."""
        with append_to_context(self.context, extra):
            yield


EXTRA_FIELD_ELAPSED_TIME = "elapsed_time"


class TimedLogger(logging.LoggerAdapter):
    """Use `time.perf_counter()` to add extra `elapsed_time` field to
    subsequent logs. Start time is set to when this object is created."""

    def __init__(
        self,
        logger: logging.Logger,
        extra: dict | None = None,
    ):
        super().__init__(logger, extra or {})
        self._start = time.perf_counter()

    def process(self, msg, kwargs):
        extra = dict(self.extra)
        extra.update(kwargs.get(EXTRA_FIELD, {}))
        extra[EXTRA_FIELD_ELAPSED_TIME] = time.perf_counter() - self._start
        kwargs[EXTRA_FIELD] = extra
        return msg, kwargs
