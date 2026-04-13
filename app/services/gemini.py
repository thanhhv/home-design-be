import logging

import google.generativeai as genai

from app.config import Settings
from app.core.exceptions import GeminiServiceError
from app.services.base import BaseService

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """Bạn là chuyên gia viết prompt cho Stable Diffusion chuyên về kiến trúc nhà ở Việt Nam.

Nhiệm vụ: Nhận mô tả nhà bằng tiếng Việt từ user,
chuyển thành 1 đoạn prompt tiếng Anh tối ưu cho Stable Diffusion.

Yêu cầu output:
- Chỉ trả về prompt, không giải thích
- Tiếng Anh
- Bao gồm: style, lighting, quality tags
- Luôn kết thúc bằng: photorealistic, 8k, architectural visualization."""


class GeminiService(BaseService):
    def __init__(self, settings: Settings) -> None:
        genai.configure(api_key=settings.gemini_api_key)
        self._model = genai.GenerativeModel(
            model_name=settings.gemini_model,
            system_instruction=_SYSTEM_PROMPT,
        )
        self._timeout = settings.gemini_timeout

    async def generate_sd_prompt(self, description: str) -> str:
        """Transform a Vietnamese house description into an optimized Stable Diffusion prompt.

        Args:
            description: Vietnamese text describing the desired house design.

        Returns:
            An English Stable Diffusion prompt string.

        Raises:
            GeminiServiceError: If the API call fails or returns an empty response.
        """
        try:
            logger.debug("Sending description to Gemini (len=%d)", len(description))
            response = await self._model.generate_content_async(
                description,
                request_options={"timeout": self._timeout},
            )
            prompt = response.text.strip()
            if not prompt:
                raise GeminiServiceError("Gemini returned an empty prompt")
            logger.debug("Gemini prompt received (len=%d)", len(prompt))
            return prompt
        except GeminiServiceError:
            raise
        except Exception as exc:
            raise GeminiServiceError(f"Gemini API error: {exc}") from exc

    async def health_check(self) -> bool:
        try:
            await self.generate_sd_prompt("nhà 1 tầng đơn giản")
            return True
        except Exception:
            return False
