from __future__ import annotations
import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import api_router
from app.core.config import get_settings
from app.core.errors import install_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import ApiVersionMiddleware, RequestIdMiddleware
from app.storage.database import get_session_factory
from app.storage.cleanup import cleanup_expired_records

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)


async def _periodic_expiry_cleanup() -> None:
    while True:
        await asyncio.sleep(900)
        try:
            factory = get_session_factory()
            with factory() as session:
                removed = cleanup_expired_records(session)
            if removed:
                logger.info("Expired ECG records removed count=%s", removed)
        except Exception:
            # Do not log record content or signal data. Cleanup retries on the next cycle.
            logger.exception("Periodic ECG record expiry cleanup failed")


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(_periodic_expiry_cleanup())
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass


app = FastAPI(
    title="ECG Beat Review API",
    version=settings.api_version,
    description=(
        "Educational ECG beat review and annotation assistance. "
    ),
    openapi_url=f"{settings.api_v1_prefix}/openapi.json",
    docs_url=f"{settings.api_v1_prefix}/docs",
    redoc_url=f"{settings.api_v1_prefix}/redoc",
    lifespan=lifespan,
)

app.add_middleware(ApiVersionMiddleware, api_version=settings.api_version)
app.add_middleware(RequestIdMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-API-Version", "X-Request-ID"],
)
install_exception_handlers(app)
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/", include_in_schema=False)
async def root() -> dict[str, str]:
    return {"service": "ECG Beat Review API", "docs": f"{settings.api_v1_prefix}/docs"}
