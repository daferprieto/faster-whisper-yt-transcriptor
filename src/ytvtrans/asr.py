"""Transcribes audio with faster-whisper (CTranslate2) and VAD batching."""

from pathlib import Path

from .config import Config
from .transcript import Segment, Transcript

_MODELS: dict[tuple, tuple] = {}

# VAD removes the silent padding where Whisper invents text, and 500 ms keeps
# short pauses inside one utterance instead of cutting the sentence.
_VAD = {"min_silence_duration_ms": 500}
# Whisper loops on long silences; dropping anything longer than 2 s resets it.
_HALLUCINATION_SILENCE_S = 2.0


def transcribe_audio(path: Path, config: Config) -> Transcript:
    """Return the transcript of an audio or video file."""
    model, batched = _load(config)
    segments, info = batched.transcribe(
        str(path),
        language=config.language,
        beam_size=config.beam_size,
        batch_size=config.batch_size,
        vad_filter=True,
        vad_parameters=_VAD,
        word_timestamps=True,
        hallucination_silence_threshold=_HALLUCINATION_SILENCE_S,
        condition_on_previous_text=False,
        hotwords=config.hotwords or None,
    )
    collected = [
        Segment(start=s.start, end=s.end, text=s.text.strip()) for s in segments if s.text.strip()
    ]
    return Transcript(
        text=" ".join(s.text for s in collected),
        language=info.language,
        engine="whisper",
        model=config.model,
        is_generated=False,
        segments=collected,
    )


def _load(config: Config):
    key = (
        config.model,
        config.resolved_device(),
        config.resolved_compute_type(),
        config.cpu_threads,
    )
    if key not in _MODELS:
        from faster_whisper import BatchedInferencePipeline, WhisperModel

        model = WhisperModel(
            config.model,
            device=key[1],
            compute_type=key[2],
            cpu_threads=key[3],
        )
        _MODELS[key] = (model, BatchedInferencePipeline(model=model))
    return _MODELS[key]
