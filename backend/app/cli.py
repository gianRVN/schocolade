import logging
import click
import uvicorn
from app.settings import settings
log = logging.getLogger(__name__)



@click.command
def server():
    """Run app server, dev or prod depends on settings."""
    extra_args = {
        "use_colors": True,
        "log_config": None,
    }
    if settings.env == "local":
        extra_args["reload"] = True
    uvicorn.run(
        "app.api:router", host="0.0.0.0", port=settings.port, **extra_args
    )