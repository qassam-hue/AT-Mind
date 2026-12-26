"""Abstract provider interface for multimodal AI models."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class AIProvider(ABC):
    @abstractmethod
    async def generate(
        self,
        prompt: str,
        image_paths: list[str],
        output_schema: dict[str, Any] | None = None,
    ) -> tuple[str, dict[str, Any]]:
        """Return (raw_text, usage_dict). usage_dict has tokens/cost/latency."""
        raise NotImplementedError
