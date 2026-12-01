"""Text produced by one engine for one video."""

from dataclasses import dataclass, field


@dataclass
class Segment:
    start: float
    end: float
    text: str


@dataclass
class Transcript:
    """Text plus the provenance needed to trust it."""

    text: str
    language: str | None = None
    engine: str = ""
    model: str = ""
    is_generated: bool = False
    segments: list[Segment] = field(default_factory=list)

    def clean_text(self) -> str:
        return " ".join(self.text.split())
