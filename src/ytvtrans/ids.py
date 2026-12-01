"""Extracts the YouTube video id from a URL or a bare id."""

import re
from urllib.parse import parse_qs, urlparse

_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def parse_video_id(url_or_id: str) -> str:
    """Return the 11-character video id of a YouTube URL or id."""
    candidate = url_or_id.strip()
    if _ID.match(candidate):
        return candidate

    parsed = urlparse(candidate if "//" in candidate else "https://" + candidate)
    host = parsed.netloc.removeprefix("www.")
    if host == "youtu.be":
        return _segment(parsed.path, 0)
    query_id = parse_qs(parsed.query).get("v", [""])[0]
    if query_id:
        return query_id
    if host.endswith("youtube.com") and parsed.path.startswith(("/shorts/", "/embed/", "/live/")):
        return _segment(parsed.path, 1)
    raise ValueError(f"not a YouTube video: {url_or_id}")


def _segment(path: str, index: int) -> str:
    parts = [part for part in path.split("/") if part]
    if len(parts) <= index:
        raise ValueError(f"missing video id in path: {path}")
    return parts[index]
