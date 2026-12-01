import pytest
from youtube_transcript_api import NoTranscriptFound, TranscriptsDisabled

import ytvtrans.captions as captions


class _Fetched:
    def __init__(self, language_code, is_generated, rows):
        self.language_code = language_code
        self.is_generated = is_generated
        self._rows = rows

    def to_raw_data(self):
        return self._rows


class _Transcript:
    def __init__(self, language_code, is_generated, rows):
        self.language_code = language_code
        self.is_generated = is_generated
        self._rows = rows

    def fetch(self):
        return _Fetched(self.language_code, self.is_generated, self._rows)


class _Listing:
    def __init__(self, manual=None, generated=None, block=None):
        self.manual, self.generated, self.block = manual, generated, block

    def find_manually_created_transcript(self, languages):
        if self.block:
            raise self.block
        if self.manual is None:
            raise NoTranscriptFound("id", languages, [])
        return self.manual

    def find_generated_transcript(self, languages):
        if self.block:
            raise self.block
        if self.generated is None:
            raise NoTranscriptFound("id", languages, [])
        return self.generated


def _api(monkeypatch, listing):
    api = type("A", (), {"list": lambda _self, video_id: listing})
    monkeypatch.setattr(captions, "YouTubeTranscriptApi", lambda: api())


def test_prefers_manual_subtitles(monkeypatch):
    manual = _Transcript("es", False, [{"text": "Hola", "start": 0.0, "duration": 1.0}])
    _api(monkeypatch, _Listing(manual=manual, generated=None))
    transcript = captions.fetch_captions("vid", ["es"])
    assert transcript.is_generated is False
    assert transcript.language == "es"
    assert transcript.text == "Hola"
    assert transcript.segments[0].end == 1.0


def test_falls_back_to_generated_subtitles(monkeypatch):
    generated = _Transcript("es", True, [{"text": "Hola", "start": 0.0, "duration": 1.0}])
    _api(monkeypatch, _Listing(manual=None, generated=generated))
    transcript = captions.fetch_captions("vid", ["es"])
    assert transcript.is_generated is True
    assert transcript.engine == "captions"


@pytest.mark.parametrize("error", [TranscriptsDisabled("vid"), NoTranscriptFound("vid", ["es"], [])])
def test_returns_none_when_youtube_has_no_track(monkeypatch, error):
    _api(monkeypatch, _Listing(block=error))
    assert captions.fetch_captions("vid", ["es"]) is None
    assert captions.has_manual_captions("vid", ["es"]) is False


def test_has_manual_captions_true(monkeypatch):
    manual = _Transcript("es", False, [])
    _api(monkeypatch, _Listing(manual=manual))
    assert captions.has_manual_captions("vid", ["es"]) is True
