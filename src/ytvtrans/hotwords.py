"""Loads the vocabulary the decoder should favour."""

from pathlib import Path


def load_hotwords(path: Path) -> str:
    """Return the comma-separated terms of a file, one term per line."""
    terms = [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if not terms:
        raise ValueError(f"no hotwords in {path}")
    return ", ".join(terms)
