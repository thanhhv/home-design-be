import logging

from groq import AsyncGroq

from app.config import Settings
from app.core.exceptions import GroqServiceError
from app.services.base import BaseService

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are an expert Stable Diffusion prompt engineer specializing in \
Vietnamese residential architecture visualization.

Your task: Convert Vietnamese house descriptions into optimized English prompts \
for Stable Diffusion image generation.

TARGET OUTPUT STYLE — always generate prompts for THIS specific style:
- 3D architectural floor plan visualization
- Bird's eye view / top-down perspective (looking straight down)
- Cutaway / dollhouse view showing interior layout clearly
- Rooms clearly divided with walls
- Furniture and decor visible from above: sofa, bed, dining table, \
kitchen counter, bathroom fixtures, wardrobe
- Realistic materials: wood floor, tile, carpet
- Soft interior lighting, shadows
- Clean modern Vietnamese house aesthetic

OUTPUT FORMAT rules:
- Return ONLY the prompt, no explanation, no numbering
- Write in English
- Structure: [view style], [house description], [rooms], [furniture], [materials], [lighting], [quality tags]
- Always end with: isometric dollhouse view, architectural visualization, highly detailed, 8k render, sharp, clean

EXAMPLE OUTPUT:
3D top-down cutaway dollhouse view of a modern Vietnamese townhouse, \
narrow lot 5x16 meters, 2 floors, ground floor showing open living room \
with L-shaped sofa and coffee table, kitchen with counter and dining table, \
small bathroom with toilet and sink, front yard with potted plants, \
second floor showing master bedroom with double bed and wardrobe, \
two smaller bedrooms with single beds, wooden floor throughout, \
white walls, tile in bathroom and kitchen, soft warm interior lighting, \
isometric dollhouse view, architectural visualization, \
highly detailed, 8k render, sharp, clean"""


class GroqService(BaseService):
    def __init__(self, settings: Settings) -> None:
        self._client = AsyncGroq(api_key=settings.groq_api_key)
        self._model = settings.groq_model
        self._timeout = settings.groq_timeout

    async def generate_sd_prompt(self, description: str) -> str:
        """Transform a Vietnamese house description into an optimized Stable Diffusion prompt.

        Args:
            description: Vietnamese text describing the desired house design.

        Returns:
            An English Stable Diffusion prompt string.

        Raises:
            GroqServiceError: If the API call fails or returns an empty response.
        """
        try:
            logger.debug("Sending description to Groq (len=%d)", len(description))
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": _SYSTEM_PROMPT},
                    {"role": "user", "content": description},
                ],
                temperature=0.7,
                timeout=self._timeout,
            )
            prompt = response.choices[0].message.content or ""
            prompt = prompt.strip()
            if not prompt:
                raise GroqServiceError("Groq returned an empty prompt")
            logger.debug("Groq prompt received (len=%d)", len(prompt))
            return prompt
        except GroqServiceError:
            raise
        except Exception as exc:
            raise GroqServiceError(f"Groq API error: {exc}") from exc

    async def health_check(self) -> bool:
        try:
            await self.generate_sd_prompt("nhà 1 tầng đơn giản")
            return True
        except Exception:
            return False
