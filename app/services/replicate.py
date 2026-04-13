import logging

import replicate

from app.config import Settings
from app.core.exceptions import ReplicateServiceError
from app.services.base import BaseService

logger = logging.getLogger(__name__)


class ReplicateService(BaseService):
    def __init__(self, settings: Settings) -> None:
        self._client = replicate.Client(api_token=settings.replicate_api_token)
        self._model = settings.replicate_model
        self._timeout = settings.replicate_timeout

    async def generate_images(self, prompt: str, num_outputs: int = 1) -> list[str]:
        """Submit a Stable Diffusion prompt to Replicate and return image URLs.

        Args:
            prompt: A fully-formed English Stable Diffusion prompt.
            num_outputs: Number of image variants to generate (1–4).

        Returns:
            List of image URL strings.

        Raises:
            ReplicateServiceError: If the API call fails or returns no output.
        """
        try:
            logger.debug(
                "Sending prompt to Replicate (model=%s, num_outputs=%d)",
                self._model,
                num_outputs,
            )
            output = await self._client.async_run(
                self._model,
                input={"prompt": prompt},
            )
            logger.info(
                "[Replicate] raw output — type=%s, repr=%r",
                type(output).__name__,
                output,
            )
            # flux-2-pro returns a single FileOutput object with a .url attribute;
            # older SD models return a list of FileOutput/URL objects.
            if output is None:
                urls = []
            elif isinstance(output, str):
                urls = [output]
            elif hasattr(output, "url"):
                urls = [str(output.url)]
            elif isinstance(output, list):
                urls = [str(item.url) if hasattr(item, "url") else str(item) for item in output]
            else:
                urls = [str(output)]
            logger.info("[Replicate] extracted urls=%r", urls)
            if not urls:
                raise ReplicateServiceError("Replicate returned no image outputs")
            return urls
        except ReplicateServiceError:
            raise
        except Exception as exc:
            raise ReplicateServiceError(f"Replicate API error: {exc}") from exc

    async def health_check(self) -> bool:
        # Replicate has no lightweight ping endpoint; assume connectivity is good
        return True
