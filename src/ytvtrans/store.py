"""Reads and writes transcripts as JSON Lines, one video per line."""

import json
import sys
from pathlib import Path

from .transcript import Transcript

DOCUMENT_TYPE = "Document"


def make_record(url: str, video_id: str, meta: dict, transcript: Transcript) -> dict:
    """Build the JSON Lines record of one video."""
    return {
        "id": None,
        "type": DOCUMENT_TYPE,
        "page_content": transcript.clean_text(),
        "metadata": {
            "source": url,
            "video_id": video_id,
            "title": meta.get("title") or "",
            "description": meta.get("description") or "",
            "duration": meta.get("duration"),
            "language": transcript.language,
            "engine": transcript.engine,
            "model": transcript.model,
            "is_generated": transcript.is_generated,
        },
    }


def write_jsonl(records: list[dict], out: Path | None) -> None:
    """Write records to a file, or to stdout when out is None."""
    lines = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
    if out is None:
        sys.stdout.write(lines)
        sys.stdout.flush()
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a", encoding="utf-8") as handle:
        handle.write(lines)


def read_jsonl(path: Path | None) -> list[dict]:
    """Read records from a file, or from stdin when path is None."""
    stream = sys.stdin if path is None else path.open("r", encoding="utf-8")
    try:
        return [json.loads(line) for line in stream if line.strip()]
    finally:
        if path is not None:
            stream.close()


def done_video_ids(path: Path) -> set[str]:
    """Return the video ids already present in an output file."""
    if not path.exists():
        return set()
    return {record["metadata"].get("video_id", "") for record in read_jsonl(path)}
