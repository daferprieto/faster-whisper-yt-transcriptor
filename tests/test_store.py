import json

from ytvtrans.store import done_video_ids, make_record, read_jsonl, write_jsonl
from ytvtrans.transcript import Transcript


def _record(video_id="abc12345678"):
    meta = {"title": "T", "description": "D", "duration": 10}
    transcript = Transcript("hola  mundo", language="es", engine="whisper", model="turbo")
    return make_record(f"https://youtu.be/{video_id}", video_id, meta, transcript)


def test_make_record_keeps_langchain_shape():
    record = _record()
    assert set(record) == {"id", "type", "page_content", "metadata"}
    assert record["type"] == "Document"
    assert record["page_content"] == "hola mundo"
    assert record["metadata"]["source"] == "https://youtu.be/abc12345678"
    assert record["metadata"]["duration"] == 10
    assert record["metadata"]["is_generated"] is False


def test_make_record_survives_missing_metadata():
    record = make_record("https://youtu.be/x", "x", {}, Transcript("texto"))
    assert record["metadata"]["title"] == ""
    assert record["metadata"]["duration"] is None


def test_write_jsonl_appends_and_reads_back(tmp_path):
    out = tmp_path / "out" / "t.jsonl"
    write_jsonl([_record("aaaaaaaaaaa")], out)
    write_jsonl([_record("bbbbbbbbbbb")], out)
    assert [r["metadata"]["video_id"] for r in read_jsonl(out)] == ["aaaaaaaaaaa", "bbbbbbbbbbb"]


def test_write_jsonl_keeps_accents(tmp_path):
    out = tmp_path / "t.jsonl"
    record = _record()
    record["page_content"] = "gestión de importaciones"
    write_jsonl([record], out)
    assert "gestión" in out.read_text(encoding="utf-8")
    assert json.loads(out.read_text(encoding="utf-8"))["page_content"] == "gestión de importaciones"


def test_done_video_ids_is_empty_without_output(tmp_path):
    assert done_video_ids(tmp_path / "missing.jsonl") == set()
