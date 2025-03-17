# import modules and include routers
from concurrent.futures import ProcessPoolExecutor

from app import app_logging  # noqa: F401

__all__ = ["app_logging", "app_executor"]

app_executor: ProcessPoolExecutor | None = None
