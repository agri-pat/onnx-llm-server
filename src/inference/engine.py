"""Core inference engine interface."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncIterator


@dataclass
class GenerationConfig:
    """Configuration for text generation."""

    max_tokens: int = 100
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 50
    stop_sequences: list[str] | None = None
    repetition_penalty: float = 1.0


@dataclass
class GenerationResult:
    """Result of text generation."""

    text: str
    tokens: int
    prompt_tokens: int
    finish_reason: str
    latency_ms: float


class InferenceEngine(ABC):
    """Abstract base class for inference engines."""

    @abstractmethod
    async def load(self, model_path: str, **kwargs) -> None:
        """Load a model from the given path."""
        pass

    @abstractmethod
    async def unload(self) -> None:
        """Unload the current model."""
        pass

    @abstractmethod
    def is_loaded(self) -> bool:
        """Check if a model is loaded."""
        pass

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        config: GenerationConfig,
    ) -> GenerationResult:
        """Generate text from a prompt."""
        pass

    @abstractmethod
    async def generate_batch(
        self,
        prompts: list[str],
        config: GenerationConfig,
    ) -> list[GenerationResult]:
        """Generate text for multiple prompts."""
        pass

    @abstractmethod
    async def generate_stream(
        self,
        prompt: str,
        config: GenerationConfig,
    ) -> AsyncIterator[str]:
        """Generate text as a stream of tokens."""
        pass

    @abstractmethod
    def get_model_info(self) -> dict:
        """Get information about the loaded model."""
        pass

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Count the number of tokens in a text."""
        pass
