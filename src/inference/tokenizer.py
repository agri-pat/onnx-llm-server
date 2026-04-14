"""Tokenizer management."""

from pathlib import Path
from typing import Any


class Tokenizer:
    """Tokenizer wrapper for consistent interface."""

    def __init__(self, tokenizer_path: str | None = None, tokenizer_type: str = "auto"):
        self._tokenizer = None
        self._type = tokenizer_type

        if tokenizer_path:
            self.load(tokenizer_path)

    def load(self, tokenizer_path: str) -> None:
        """Load a tokenizer from path."""
        path = Path(tokenizer_path)

        if not path.exists():
            # Try to load from HuggingFace
            try:
                from transformers import AutoTokenizer
                self._tokenizer = AutoTokenizer.from_pretrained(tokenizer_path)
                return
            except ImportError:
                pass

            raise FileNotFoundError(f"Tokenizer not found: {tokenizer_path}")

        # Load from local path
        try:
            from transformers import AutoTokenizer
            self._tokenizer = AutoTokenizer.from_pretrained(str(path))
        except ImportError:
            # Fallback to simple tokenizer
            self._tokenizer = None

    def encode(self, text: str, **kwargs) -> list[int]:
        """Encode text to token IDs."""
        if self._tokenizer:
            return self._tokenizer.encode(text, **kwargs)

        # Fallback: simple character encoding
        return [ord(c) for c in text]

    def decode(self, token_ids: list[int], **kwargs) -> str:
        """Decode token IDs to text."""
        if self._tokenizer:
            return self._tokenizer.decode(token_ids, **kwargs)

        # Fallback: simple character decoding
        return "".join(chr(t) if 0 < t < 128 else "" for t in token_ids)

    @property
    def vocab_size(self) -> int:
        """Get vocabulary size."""
        if self._tokenizer:
            return len(self._tokenizer)
        return 128  # ASCII fallback

    @property
    def bos_token_id(self) -> int | None:
        """Get beginning-of-sequence token ID."""
        if self._tokenizer:
            return getattr(self._tokenizer, "bos_token_id", None)
        return None

    @property
    def eos_token_id(self) -> int | None:
        """Get end-of-sequence token ID."""
        if self._tokenizer:
            return getattr(self._tokenizer, "eos_token_id", None)
        return None


def get_tokenizer(tokenizer_name: str | None = None) -> Tokenizer:
    """Get a tokenizer by name or path."""
    return Tokenizer(tokenizer_name) if tokenizer_name else Tokenizer()
