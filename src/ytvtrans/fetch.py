"""Downloads the audio and reads the metadata of a YouTube video."""

from pathlib import Path

import yt_dlp

# quiet + noprogress keep stdout clean for JSON Lines output.
_QUIET = {"quiet": True, "no_warnings": True, "noprogress": True, "noplaylist": True}


def fetch_metadata(url: str) -> dict:
    """Return yt-dlp's info dict without downloading media."""
    with yt_dlp.YoutubeDL({**_QUIET, "skip_download": True}) as ydl:
        return ydl.extract_info(url, download=False)


def fetch_audio(url: str, dest_dir: Path) -> Path:
    """Download the best audio stream and return the media file path."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    opts = {**_QUIET, "format": "bestaudio/best", "outtmpl": str(dest_dir / "%(id)s.%(ext)s")}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        path = Path(ydl.prepare_filename(info))
    if not path.exists():
        raise FileNotFoundError(f"yt-dlp wrote no audio for {url}")
    return path
