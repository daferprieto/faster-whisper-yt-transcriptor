"""Transcribes audio with CrisperWhisper in intended-text mode."""

from pathlib import Path

from .config import Config
from .transcript import Transcript

_MODELS: dict[str, object] = {}


def transcribe_audio(path: Path, config: Config) -> Transcript:
    """Return the transcript of an audio or video file.

    CrisperWhisper reports no segment boundaries, so segments stay empty.
    """
    model = _load(config)
    result = model.transcribe(str(path), language=config.language)
    return Transcript(
        text=result.text,
        language=config.language,
        engine="crisper",
        model=config.model,
        is_generated=False,
    )


def _load(config: Config):
    if config.model not in _MODELS:
        from crisperwhisper import CrisperWhisperModel

        _MODELS[config.model] = CrisperWhisperModel(config.model)
    return _MODELS[config.model]
