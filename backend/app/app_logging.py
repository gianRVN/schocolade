import logging
import logging.handlers
import sys
from typing import List

from asgi_correlation_id import correlation_id
from pythonjsonlogger import orjson
from rich.console import Console
from rich.logging import RichHandler
from rich.traceback import install

from app.settings import settings

root_logging_handlers: List[RichHandler] | List[logging.StreamHandler] = []


LOGFORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

default_handler = logging.StreamHandler(sys.stdout)
default_handler.setFormatter(logging.Formatter(LOGFORMAT))

root_logging_handlers = [
    default_handler,
]


# reset all handlers and enable propagation
for name in logging.root.manager.loggerDict.keys():
    logging.getLogger(name).handlers = []
    logging.getLogger(name).propagate = True

# configure root logger
logging.basicConfig(
    level=settings.logging_level,
    handlers=root_logging_handlers,
)

settings.logging_root.mkdir(exist_ok=True)

# Write to files to be read by the datadog agent
log_handler = logging.handlers.RotatingFileHandler(
    filename=settings.logging_root / settings.logging_filename,
    maxBytes=settings.logging_max_filesize,
    backupCount=settings.logging_backup_count,
)

# Enables structured logging
log_formatter = orjson.OrjsonFormatter(
    fmt="{levelname} {name} {message} {correlation_id}",
    style="{",
    timestamp=True,
)
log_handler.setFormatter(log_formatter)

# We are only using structured logging for this specific logger for now
logger = logging.getLogger("verify.engine")
logger.addHandler(log_handler)
logger.setLevel(settings.logging_engine_level)


# Update log record factory to provide correlation_id attribute
old_factory = logging.getLogRecordFactory()


def record_factory(*args, **kwargs):
    record = old_factory(*args, **kwargs)
    record.correlation_id = correlation_id.get()
    return record


logging.setLogRecordFactory(record_factory)
