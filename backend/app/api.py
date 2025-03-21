import asyncio
from contextlib import asynccontextmanager
from uuid import uuid4

# @see: https://github.com/snok/asgi-correlation-id for details
from asgi_correlation_id import CorrelationIdMiddleware, correlation_id
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exception_handlers import http_exception_handler
from fastapi.middleware.cors import CORSMiddleware

from app.settings import settings
from app.test_details.api import router as test_details_router
from app.test_stats.api import router as test_stats_router
from app.test_details.details_loader import default_loader


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Handle api router startup & shutdown sequences."""
    await asyncio.gather(
        default_loader.load_details()
    )
    yield


router = FastAPI(title="Verify Portal API", lifespan=lifespan)
router.include_router(test_stats_router)
router.include_router(test_details_router)

origins = [
    # 8088 is FE port used by Harsha (value labs)
    # since 9000 is a security port in valuelabs
    "http://localhost:8080",
    "http://0.0.0.0:8080",
    "http://localhost:9000",
    "http://0.0.0.0:9000",
] + [settings.frontend_url]

router.add_middleware(
    CORSMiddleware,  # type: ignore
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=[settings.tracing_id_header],
)

router.add_middleware(
    CorrelationIdMiddleware,  # type: ignore
    header_name=settings.tracing_id_header,
    update_request_header=True,
    generator=lambda: uuid4().hex,
    validator=lambda a: bool(a),
    transformer=lambda a: a,
)


@router.exception_handler(Exception)
async def unhandled_exception_handler(
    request: Request, exc: Exception
) -> Response:
    return await http_exception_handler(
        request,
        HTTPException(
            500,
            "Internal server error",
            headers={settings.tracing_id_header: correlation_id.get() or ""},
        ),
    )


# TODO: fix it
# router.add_middleware(APILogger)
