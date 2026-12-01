"""Renders transcripts as SubRip subtitles."""

from .transcript import Segment


def format_srt(segments: list[Segment]) -> str:
    """Return the SRT text for the segments."""
    blocks = [
        f"{index}\n{_timestamp(segment.start)} --> {_timestamp(segment.end)}\n{segment.text}"
        for index, segment in enumerate(segments, start=1)
    ]
    return "\n\n".join(blocks) + "\n"


def _timestamp(seconds: float) -> str:
    millis = int(round(seconds * 1000))
    hours, rest = divmod(millis, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    secs, millis = divmod(rest, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"
