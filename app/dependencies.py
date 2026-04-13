from fastapi import Request

from app.services.groq import GroqService
from app.services.replicate import ReplicateService


def get_groq_service(request: Request) -> GroqService:
    """Retrieve the GroqService singleton from app state."""
    return request.app.state.groq


def get_replicate_service(request: Request) -> ReplicateService:
    """Retrieve the ReplicateService singleton from app state."""
    return request.app.state.replicate
