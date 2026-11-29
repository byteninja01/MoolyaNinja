"""Main FastAPI application entrypoint for Moolya AI."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from moolya.api.v1.endpoints.health import health_check
from moolya.api.v1.router import api_router
from moolya.core.config import settings
from moolya.core.errors import MoolyaException, moolya_exception_handler
from moolya.core.logging import logger, setup_logging
from moolya.db.session import init_db


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan context for startup and shutdown routines."""
    setup_logging(debug=settings.DEBUG)
    logger.info(f"Starting {settings.APP_NAME} in '{settings.APP_ENV}' mode...")

    # Initialize DB schema if needed
    try:
        await init_db()
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.warning(f"Database auto-init encountered notice: {e}")

    yield

    logger.info(f"Shutting down {settings.APP_NAME}...")


def create_application() -> FastAPI:
    """Create and configure FastAPI instance."""
    app = FastAPI(
        title="Moolya AI",
        description=(
            "India-first, multilingual shopping intelligence platform. "
            "Understands customer intent in English, Hindi, and Hinglish, retrieves and compares "
            "products across providers, provides auditable evidence, and redirects to verified merchants."
        ),
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # CORS configuration
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            origin.strip()
            for origin in settings.FRONTEND_ORIGINS.split(",")
            if origin.strip()
        ],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception Handlers
    app.add_exception_handler(MoolyaException, moolya_exception_handler)

    # Top-level GET /health endpoint (required by Section 9)
    app.add_api_route("/health", health_check, methods=["GET"], tags=["System"])

    # Include API v1 router under /api/v1
    app.include_router(api_router, prefix="/api/v1")

    return app


app = create_application()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "moolya.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
