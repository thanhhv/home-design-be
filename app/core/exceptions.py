import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class HomeDesignBaseError(Exception):
    """Base for all domain errors."""


class GeminiServiceError(HomeDesignBaseError):
    """Raised when the Gemini API call fails."""


class ReplicateServiceError(HomeDesignBaseError):
    """Raised when the Replicate API call fails."""


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(GeminiServiceError)
    async def gemini_error_handler(request: Request, exc: GeminiServiceError) -> JSONResponse:
        logger.error("Gemini service error: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_502_BAD_GATEWAY,
            content={"error": {"code": "GEMINI_ERROR", "message": str(exc)}},
        )

    @app.exception_handler(ReplicateServiceError)
    async def replicate_error_handler(
        request: Request, exc: ReplicateServiceError
    ) -> JSONResponse:
        logger.error("Replicate service error: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_502_BAD_GATEWAY,
            content={"error": {"code": "REPLICATE_ERROR", "message": str(exc)}},
        )

    @app.exception_handler(Exception)
    async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled error on %s %s", request.method, request.url)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": {"code": "INTERNAL_ERROR", "message": "An unexpected error occurred"}},
        )
