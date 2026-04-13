from fastapi import Request

from app.services.gemini import GeminiService
from app.services.replicate import ReplicateService


def get_gemini_service(request: Request) -> GeminiService:
    """Retrieve the GeminiService singleton from app state."""
    return request.app.state.gemini


def get_replicate_service(request: Request) -> ReplicateService:
    """Retrieve the ReplicateService singleton from app state."""
    return request.app.state.replicate
