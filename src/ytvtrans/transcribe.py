"""Turns one YouTube URL into one transcript record."""

import tempfile
from pathlib import Path

from . import asr, captions, crisper, fetch, srt
from .config import Config
from .ids import parse_video_id
from .store import make_record
from .transcript import Transcript


def transcribe_url(
    url: str,
    config: Config,
    keep_audio: Path | None = None,
    srt_dir: Path | None = None,
) -> dict:
    """Return the JSON Lines record of a video."""
    video_id = parse_video_id(url)
    meta = fetch.fetch_metadata(url)
    transcript = _transcribe(meta, video_id, url, config, keep_audio)
    if srt_dir is not None and transcript.segments:
        srt_dir.mkdir(parents=True, exist_ok=True)
        (srt_dir / f"{video_id}.srt").write_text(srt.format_srt(transcript.segments), "utf-8")
    return make_record(url, video_id, meta, transcript)


def _transcribe(meta, video_id, url, config, keep_audio) -> Transcript:
    languages = [config.language] if config.language else ["es", "en"]
    if config.engine in ("auto", "captions"):
        wanted = config.engine == "captions" or captions.has_manual_captions(video_id, languages)
        if wanted:
            found = captions.fetch_captions(video_id, languages)
            if found is not None:
                return found
            if config.engine == "captions":
                raise RuntimeError(f"no subtitles for {video_id}")
    return _from_audio(url, config, keep_audio)


def _from_audio(url: str, config: Config, keep_audio: Path | None) -> Transcript:
    if keep_audio is not None:
        return _engine(config).transcribe_audio(fetch.fetch_audio(url, keep_audio), config)
    with tempfile.TemporaryDirectory(prefix="ytvtrans-") as tmp:
        audio = fetch.fetch_audio(url, Path(tmp))
        return _engine(config).transcribe_audio(audio, config)


def _engine(config: Config):
    return crisper if config.engine == "crisper" else asr
