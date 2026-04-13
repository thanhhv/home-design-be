from abc import ABC, abstractmethod


class BaseService(ABC):
    """Marker base class for all external API services."""

    @abstractmethod
    async def health_check(self) -> bool:
        """Verify the service is reachable."""
        ...
