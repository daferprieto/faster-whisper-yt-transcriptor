"""Measures how close transcripts are to a reference, in WER and CER."""

from dataclasses import dataclass

import jiwer

from .textnorm import normalize


@dataclass
class Score:
    video_id: str
    words: int
    wer: float
    cer: float


def score_pair(reference: str, hypothesis: str, video_id: str = "") -> Score:
    """Compare one hypothesis against one reference."""
    ref, hyp = normalize(reference), normalize(hypothesis)
    if not ref:
        raise ValueError(f"empty reference for {video_id or 'video'}")
    return Score(
        video_id=video_id,
        words=len(ref.split()),
        wer=jiwer.wer(ref, hyp),
        cer=jiwer.cer(ref, hyp),
    )


def score_records(pred: list[dict], ref: list[dict]) -> list[Score]:
    """Compare records matched by video id; unseen hypotheses score 1.0."""
    references = {_key(r): r for r in ref}
    hypotheses = {_key(r): r for r in pred}
    missing = [key for key in references if key not in hypotheses]
    if missing:
        raise ValueError(f"{len(missing)} references without hypothesis: {', '.join(missing[:5])}")
    return [
        score_pair(references[key]["page_content"], hypotheses[key]["page_content"], key)
        for key in references
    ]


def summary(scores: list[Score]) -> dict:
    """Return corpus WER/CER weighted by reference length."""
    words = sum(s.words for s in scores) or 1
    return {
        "videos": len(scores),
        "words": words,
        "wer": sum(s.wer * s.words for s in scores) / words,
        "cer": sum(s.cer for s in scores) / max(len(scores), 1),
    }


def _key(record: dict) -> str:
    meta = record.get("metadata", {})
    return meta.get("video_id") or meta.get("source", "")
