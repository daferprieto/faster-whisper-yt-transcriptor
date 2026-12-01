"""Reads the subtitles YouTube already has, preferring human-made ones."""

from youtube_transcript_api import (
    NoTranscriptFound,
    TranscriptsDisabled,
    YouTubeTranscriptApi,
)

from .transcript import Segment, Transcript


def fetch_captions(video_id: str, languages: list[str] | None = None) -> Transcript | None:
    """Return the best subtitle track, or None when the video has none."""
    languages = languages or ["es", "en"]
    api = YouTubeTranscriptApi()
    try:
        listing = api.list(video_id)
        transcript = _pick(listing, languages)
        fetched = transcript.fetch()
    except (NoTranscriptFound, TranscriptsDisabled):
        return None

    segments = [
        Segment(start=s["start"], end=s["start"] + s["duration"], text=s["text"])
        for s in fetched.to_raw_data()
    ]
    return Transcript(
        text=" ".join(s.text for s in segments),
        language=fetched.language_code,
        engine="captions",
        model="youtube",
        is_generated=fetched.is_generated,
        segments=segments,
    )


def _pick(listing, languages: list[str]):
    try:
        return listing.find_manually_created_transcript(languages)
    except NoTranscriptFound:
        return listing.find_generated_transcript(languages)


def has_manual_captions(video_id: str, languages: list[str] | None = None) -> bool:
    languages = languages or ["es", "en"]
    try:
        YouTubeTranscriptApi().list(video_id).find_manually_created_transcript(languages)
        return True
    except (NoTranscriptFound, TranscriptsDisabled):
        return False
