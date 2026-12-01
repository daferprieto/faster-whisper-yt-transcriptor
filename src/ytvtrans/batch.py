"""Transcribes many videos, skipping the ones already done."""

import sys
import time
from pathlib import Path

from .config import Config
from .ids import parse_video_id
from .store import done_video_ids, write_jsonl
from .transcribe import transcribe_url


def run_batch(
    urls: list[str],
    config: Config,
    out: Path,
    keep_audio: Path | None = None,
    srt_dir: Path | None = None,
    retries: int = 3,
) -> int:
    """Transcribe each URL, appending to out. Return the number of failures."""
    done = done_video_ids(out)
    failures = 0
    for index, url in enumerate(urls, start=1):
        video_id = parse_video_id(url)
        if video_id in done:
            _log(f"[{index}/{len(urls)}] skip {video_id} (already in {out})")
            continue
        record = _attempt(url, video_id, config, keep_audio, srt_dir, retries)
        if record is None:
            failures += 1
            continue
        write_jsonl([record], out)
        done.add(video_id)
        _log(f"[{index}/{len(urls)}] {video_id} {record['metadata'].get('engine', '?')} ok")
    return failures


def _attempt(url, video_id, config, keep_audio, srt_dir, retries) -> dict | None:
    for attempt in range(1, retries + 1):
        try:
            return transcribe_url(url, config, keep_audio=keep_audio, srt_dir=srt_dir)
        except Exception as error:
            _log(f"ytvtrans: {video_id} attempt {attempt}/{retries} failed: {error}")
            if attempt < retries:
                time.sleep(min(60, 5 * 2 ** (attempt - 1)))
    return None


def _log(message: str) -> None:
    print(message, file=sys.stderr, flush=True)
