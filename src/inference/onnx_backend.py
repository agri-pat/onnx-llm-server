"""ONNX Runtime backend implementation."""

import asyncio
import time
from pathlib import Path
from typing import AsyncIterator

import numpy as np

from src.inference.engine import GenerationConfig, GenerationResult, InferenceEngine


class ONNXBackend(InferenceEngine):
    """ONNX Runtime-based inference engine."""

    def __init__(self):
        self._session = None
        self._model_path = None
        self._tokenizer = None
        self._config = {}
        self._model_info = {}

    async def load(self, model_path: str, **kwargs) -> None:
        """Load an ONNX model."""
        import onnxruntime as ort

        self._model_path = model_path

        # Check if model exists
        path = Path(model_path)
        if not path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")

        # Load ONNX model in thread pool (can be slow)
        loop = asyncio.get_event_loop()
        self._session = await loop.run_in_executor(
            None,
            lambda: ort.InferenceSession(model_path)
        )

        # Get model info
        self._model_info = {
            "path": model_path,
            "providers": self._session.get_providers(),
            "inputs": [inp.name for inp in self._session.get_inputs()],
            "outputs": [out.name for out in self._session.get_outputs()],
        }

        # Store config
        self._config = kwargs

    async def unload(self) -> None:
        """Unload the model."""
        if self._session:
            del self._session
            self._session = None
        self._model_path = None
        self._model_info = {}

    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._session is not None

    async def generate(
        self,
        prompt: str,
        config: GenerationConfig,
    ) -> GenerationResult:
        """Generate text from a prompt."""
        if not self.is_loaded():
            raise RuntimeError("No model loaded")

        start_time = time.perf_counter()

        # Tokenize input
        input_ids = self._tokenize(prompt)

        # Generate tokens
        output_ids = await self._generate_tokens(input_ids, config)

        # Decode output
        text = self._decode(output_ids)

        latency_ms = (time.perf_counter() - start_time) * 1000

        return GenerationResult(
            text=text,
            tokens=len(output_ids) - len(input_ids),
            prompt_tokens=len(input_ids),
            finish_reason="length" if len(output_ids) >= config.max_tokens else "stop",
            latency_ms=latency_ms,
        )

    async def generate_batch(
        self,
        prompts: list[str],
        config: GenerationConfig,
    ) -> list[GenerationResult]:
        """Generate text for multiple prompts."""
        results = []
        for prompt in prompts:
            result = await self.generate(prompt, config)
            results.append(result)
        return results

    async def generate_stream(
        self,
        prompt: str,
        config: GenerationConfig,
    ) -> AsyncIterator[str]:
        """Generate text as a stream of tokens."""
        if not self.is_loaded():
            raise RuntimeError("No model loaded")

        input_ids = self._tokenize(prompt)
        current_ids = input_ids.copy()

        for _ in range(config.max_tokens):
            # Get next token
            next_token = await self._get_next_token(current_ids, config)
            if next_token is None:
                break

            current_ids.append(next_token)

            # Yield decoded token
            token_text = self._decode([next_token])
            yield token_text

            # Check stop sequences
            current_text = self._decode(current_ids)
            if config.stop_sequences:
                for stop in config.stop_sequences:
                    if stop in current_text:
                        return

    def get_model_info(self) -> dict:
        """Get model information."""
        return self._model_info.copy()

    def count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        return len(self._tokenize(text))

    def _tokenize(self, text: str) -> list[int]:
        """Tokenize text to token IDs."""
        # Simple whitespace tokenizer fallback
        # Real implementation would use proper tokenizer
        if self._tokenizer:
            return self._tokenizer.encode(text)

        # Fallback: character-level encoding
        return [ord(c) for c in text[:512]]  # Limit for safety

    def _decode(self, token_ids: list[int]) -> str:
        """Decode token IDs to text."""
        if self._tokenizer:
            return self._tokenizer.decode(token_ids)

        # Fallback: character-level decoding
        return "".join(chr(t) if t < 128 else " " for t in token_ids)

    async def _generate_tokens(
        self,
        input_ids: list[int],
        config: GenerationConfig,
    ) -> list[int]:
        """Generate output tokens."""
        current_ids = np.array([input_ids], dtype=np.int64)

        for _ in range(config.max_tokens):
            next_token = await self._get_next_token(current_ids[0].tolist(), config)
            if next_token is None:
                break
            current_ids = np.append(current_ids, [[next_token]], axis=1)

        return current_ids[0].tolist()

    async def _get_next_token(
        self,
        input_ids: list[int],
        config: GenerationConfig,
    ) -> int | None:
        """Get the next token prediction."""
        if not self._session:
            return None

        # Prepare input
        input_array = np.array([input_ids], dtype=np.int64)
        input_name = self._session.get_inputs()[0].name

        # Run inference
        loop = asyncio.get_event_loop()
        outputs = await loop.run_in_executor(
            None,
            lambda: self._session.run(None, {input_name: input_array})
        )

        # Get logits and sample
        logits = outputs[0][0, -1, :]

        # Apply temperature
        if config.temperature > 0:
            logits = logits / config.temperature

        # Apply top-p sampling
        if config.top_p < 1.0:
            sorted_indices = np.argsort(logits)[::-1]
            cumulative_probs = np.cumsum(self._softmax(logits[sorted_indices]))
            cutoff = np.searchsorted(cumulative_probs, config.top_p) + 1
            logits[sorted_indices[cutoff:]] = float("-inf")

        # Sample
        probs = self._softmax(logits)
        return int(np.random.choice(len(probs), p=probs))

    @staticmethod
    def _softmax(x: np.ndarray) -> np.ndarray:
        """Compute softmax probabilities."""
        exp_x = np.exp(x - np.max(x))
        return exp_x / exp_x.sum()
