import logging

from groq import AsyncGroq

from app.config import Settings
from app.core.exceptions import GroqServiceError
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
