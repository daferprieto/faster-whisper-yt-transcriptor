"""Normalizes text so two transcripts can be compared."""

import re

_PUNCTUATION = re.compile(r"[^\wáéíóúñü ]+", re.UNICODE)
_SPACES = re.compile(r"\s+")


def normalize(text: str) -> str:
    """Lowercase, drop punctuation and collapse whitespace."""
    return _SPACES.sub(" ", _PUNCTUATION.sub(" ", text.lower())).strip()


def words_per_minute(text: str, seconds: float) -> float:
    """Speech rate, a cheap signal of a truncated or hallucinated transcript."""
    if seconds <= 0:
        return 0.0
    return len(normalize(text).split()) / (seconds / 60)
