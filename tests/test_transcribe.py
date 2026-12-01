import pytest

import ytvtrans.transcribe as job
from ytvtrans.config import Config
from ytvtrans.transcript import Segment, Transcript

URL = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
META = {"title": "Titulo", "description": "Desc", "duration": 19}


@pytest.fixture
def calls(monkeypatch, tmp_path):
    recorded = {"audio": 0, "captions": 0, "languages": None}
    monkeypatch.setattr(job.fetch, "fetch_metadata", lambda url: META)
    monkeypatch.setattr(job, "captions", _fake_captions(recorded))
    monkeypatch.setattr(job, "asr", _fake_engine(recorded))
    monkeypatch.setattr(job.fetch, "fetch_audio", lambda url, dest: _audio(dest, recorded))
    return recorded


def _fake_captions(recorded):
    class _C:
        @staticmethod
        def has_manual_captions(video_id, languages):
            recorded["languages"] = languages
            return recorded.get("manual", False)

        @staticmethod
        def fetch_captions(video_id, languages):
            recorded["captions"] += 1
            return Transcript("texto de subtitulos", language="es", engine="captions", model="youtube")

    return _C


def _fake_engine(recorded):
    class _E:
        @staticmethod
        def transcribe_audio(path, config):
            recorded["audio"] += 1
            return Transcript(
                "texto del audio",
                language="es",
                engine="whisper",
                model=config.model,
                segments=[Segment(0.0, 1.0, "texto del audio")],
            )

    return _E


def _audio(dest, recorded):
    from pathlib import Path

    recorded["dest"] = dest
    path = Path(dest) / "jNQXAC9IVRw.webm"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"audio")
    return path


def test_auto_uses_manual_captions_when_they_exist(calls):
    calls["manual"] = True
    record = job.transcribe_url(URL, Config(engine="auto"))
    assert record["metadata"]["engine"] == "captions"
    assert record["metadata"]["video_id"] == "jNQXAC9IVRw"
    assert record["metadata"]["title"] == "Titulo"
    assert calls["audio"] == 0


def test_auto_runs_the_model_when_subtitles_are_generated_only(calls):
    calls["manual"] = False
    record = job.transcribe_url(URL, Config(engine="auto"))
    assert record["metadata"]["engine"] == "whisper"
    assert record["page_content"] == "texto del audio"
    assert calls["audio"] == 1


def test_whisper_engine_ignores_subtitles(calls):
    calls["manual"] = True
    job.transcribe_url(URL, Config(engine="whisper"))
    assert calls["audio"] == 1
    assert calls["captions"] == 0


def test_captions_engine_fails_when_youtube_has_none(calls, monkeypatch):
    monkeypatch.setattr(job.captions, "fetch_captions", lambda video_id, languages: None)
    with pytest.raises(RuntimeError):
        job.transcribe_url(URL, Config(engine="captions"))


def test_languages_follow_the_config(calls):
    job.transcribe_url(URL, Config(language="pt"))
    assert calls["languages"] == ["pt"]


def test_srt_is_written_next_to_the_output_dir(calls, tmp_path):
    srt_dir = tmp_path / "srt"
    job.transcribe_url(URL, Config(engine="whisper"), srt_dir=srt_dir)
    assert (srt_dir / "jNQXAC9IVRw.srt").read_text(encoding="utf-8").startswith("1\n00:00:00,000")


def test_kept_audio_survives_and_temporary_audio_does_not(calls, tmp_path):
    keep = tmp_path / "audio"
    job.transcribe_url(URL, Config(engine="whisper"), keep_audio=keep)
    assert (keep / "jNQXAC9IVRw.webm").exists()

    job.transcribe_url(URL, Config(engine="whisper"))
    assert not calls["dest"].exists()
