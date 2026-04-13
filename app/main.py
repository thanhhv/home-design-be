from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.routes import design as design_router
from app.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.schemas.design import HealthResponse
from app.services.gemini import GeminiService
from app.services.replicate import ReplicateService

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    setup_logging(debug=settings.debug)

    # Instantiate services once and attach to app state for zero-cost DI
    app.state.gemini = GeminiService(settings)
    app.state.replicate = ReplicateService(settings)

    yield

    # Teardown: release any resources if needed in the future


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    register_exception_handlers(app)

    # Routers
    app.include_router(design_router.router, prefix="/api/v1")

    # Health check
    @app.get(
        "/health",
        response_model=HealthResponse,
        tags=["infra"],
        summary="Health check",
    )
    async def health() -> HealthResponse:
        return HealthResponse(status="ok", version=settings.app_version)

    return app


app = create_app()
