import pytest

import ytvtrans.batch as batch
from ytvtrans.config import Config
from ytvtrans.store import read_jsonl

URL_A = "https://www.youtube.com/watch?v=aaaaaaaaaaa"
URL_B = "https://www.youtube.com/watch?v=bbbbbbbbbbb"


def _record(video_id):
    return {"id": None, "type": "Document", "page_content": "t", "metadata": {"video_id": video_id}}


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(batch.time, "sleep", lambda seconds: None)


def test_appends_each_record_and_returns_zero(tmp_path, monkeypatch):
    monkeypatch.setattr(batch, "transcribe_url", lambda url, config, **kw: _record(url[-11:]))
    out = tmp_path / "t.jsonl"
    assert batch.run_batch([URL_A, URL_B], Config(), out) == 0
    assert [r["metadata"]["video_id"] for r in read_jsonl(out)] == ["aaaaaaaaaaa", "bbbbbbbbbbb"]


def test_skips_videos_already_in_the_output(tmp_path, monkeypatch, capsys):
    out = tmp_path / "t.jsonl"
    batch.write_jsonl([_record("aaaaaaaaaaa")], out)
    calls = []
    def _second(url, config, **kw):
        calls.append(url)
        return _record("bbbbbbbbbbb")

    monkeypatch.setattr(batch, "transcribe_url", _second)
    assert batch.run_batch([URL_A, URL_B], Config(), out) == 0
    assert calls == [URL_B]
    assert "skip aaaaaaaaaaa" in capsys.readouterr().err


def test_retries_then_reports_failure(tmp_path, monkeypatch):
    attempts = []

    def _boom(url, config, **kw):
        attempts.append(url)
        raise RuntimeError("network down")

    monkeypatch.setattr(batch, "transcribe_url", _boom)
    out = tmp_path / "t.jsonl"
    assert batch.run_batch([URL_A], Config(), out, retries=3) == 1
    assert len(attempts) == 3
    assert not out.exists()


def test_a_failure_does_not_stop_the_batch(tmp_path, monkeypatch):
    def _sometimes(url, config, **kw):
        if url == URL_A:
            raise RuntimeError("boom")
        return _record("bbbbbbbbbbb")

    monkeypatch.setattr(batch, "transcribe_url", _sometimes)
    out = tmp_path / "t.jsonl"
    assert batch.run_batch([URL_A, URL_B], Config(), out, retries=1) == 1
    assert [r["metadata"]["video_id"] for r in read_jsonl(out)] == ["bbbbbbbbbbb"]
