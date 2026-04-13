import logging

from fastapi import APIRouter, Depends, status

from app.dependencies import get_gemini_service, get_replicate_service
from app.schemas.design import DesignRequest, DesignResponse
from app.services.gemini import GeminiService
from app.services.replicate import ReplicateService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/design", tags=["design"])


@router.post(
    "/generate",
    response_model=DesignResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate house design images from a Vietnamese description",
    response_description="Generated Stable Diffusion prompt and image URLs",
)
async def generate_design(
    payload: DesignRequest,
    gemini: GeminiService = Depends(get_gemini_service),
    replicate: ReplicateService = Depends(get_replicate_service),
) -> DesignResponse:
    """
    Accepts a Vietnamese house design description, converts it to an optimized
    Stable Diffusion prompt via Gemini, then generates images via Replicate.
    """
    logger.info("Design request received (description_len=%d)", len(payload.description))

    sd_prompt = await gemini.generate_sd_prompt(payload.description)
    logger.info("SD prompt generated (prompt_len=%d)", len(sd_prompt))

    image_urls = await replicate.generate_images(sd_prompt, num_outputs=payload.num_outputs)
    logger.info("Images generated (count=%d)", len(image_urls))

    return DesignResponse(
        prompt=sd_prompt,
        image_urls=image_urls,
        model="stable-diffusion",
    )
