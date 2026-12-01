"""Transcription settings, resolved once from CLI flags."""

from dataclasses import dataclass

DEFAULT_MODEL = "turbo"
ENGINES = ("auto", "whisper", "captions", "crisper")


@dataclass(frozen=True)
class Config:
    engine: str = "auto"
    model: str = DEFAULT_MODEL
    language: str | None = None
    device: str = "auto"
    compute_type: str = "auto"
    beam_size: int = 5
    batch_size: int = 8
    cpu_threads: int = 0
    hotwords: str = ""

    def resolved_device(self) -> str:
        if self.device != "auto":
            return self.device
        return "cuda" if _has_cuda() else "cpu"

    def resolved_compute_type(self) -> str:
        if self.compute_type != "auto":
            return self.compute_type
        return "float16" if self.resolved_device() == "cuda" else "int8"


def _has_cuda() -> bool:
    try:
        import ctranslate2

        return ctranslate2.get_cuda_device_count() > 0
    except Exception:
        return False
