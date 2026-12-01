import io
import json

import pytest

import ytvtrans.cli as cli

URL = "https://www.youtube.com/watch?v=jNQXAC9IVRw"


def _record(video_id="jNQXAC9IVRw", text="hola mundo"):
    return {"id": None, "type": "Document", "page_content": text, "metadata": {"video_id": video_id}}


def test_version_exits_zero(capsys):
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["--version"])
    assert exit_info.value.code == 0
    assert "ytvtrans" in capsys.readouterr().out


def test_missing_subcommand_is_a_usage_error():
    with pytest.raises(SystemExit) as exit_info:
        cli.main([])
    assert exit_info.value.code == 2


def test_transcribe_without_output_writes_stdout(monkeypatch, capsys):
    monkeypatch.setattr(cli, "transcribe_one", lambda url, config, args: _record())
    assert cli.main(["transcribe", URL]) == 0
    written = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert written[0]["metadata"]["video_id"] == "jNQXAC9IVRw"


def test_run_reads_urls_and_skips_comments(monkeypatch, tmp_path):
    seen = {}

    def _fake_batch(urls, config, out, **kw):
        seen["urls"] = urls
        return 0

    monkeypatch.setattr(cli, "run_batch", _fake_batch)
    path = tmp_path / "urls.txt"
    path.write_text("# comentario\n\n" + URL + "\n", encoding="utf-8")
    assert cli.main(["run", str(path), "-o", str(tmp_path / "t.jsonl")]) == 0
    assert seen["urls"] == [URL]


def test_run_reads_urls_from_stdin(monkeypatch, tmp_path):
    seen = {}

    def _fake_batch(urls, config, out, **kw):
        seen["urls"] = urls
        return 0

    monkeypatch.setattr(cli, "run_batch", _fake_batch)
    monkeypatch.setattr("sys.stdin", io.StringIO(URL + "\n"))
    assert cli.main(["run", "-", "-o", str(tmp_path / "t.jsonl")]) == 0
    assert seen["urls"] == [URL]


def test_run_returns_one_when_some_video_failed(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "run_batch", lambda urls, config, out, **kw: 2)
    monkeypatch.setattr("sys.stdin", io.StringIO(URL + "\n"))
    assert cli.main(["run", "-", "-o", str(tmp_path / "t.jsonl")]) == 1


def test_engine_options_reach_the_config(monkeypatch, capsys):
    captured = {}

    def _fake(url, config, args):
        captured["config"] = config
        return _record()

    monkeypatch.setattr(cli, "transcribe_one", _fake)
    cli.main(["transcribe", URL, "--model", "small", "--language", "es", "--beam-size", "3"])
    config = captured["config"]
    assert (config.model, config.language, config.beam_size) == ("small", "es", 3)


def test_transcription_errors_become_exit_code_one(monkeypatch, capsys):
    def _boom(url, config, args):
        raise RuntimeError("no subtitles")

    monkeypatch.setattr(cli, "transcribe_one", _boom)
    assert cli.main(["transcribe", URL]) == 1
    assert "ytvtrans: no subtitles" in capsys.readouterr().err


def test_eval_prints_tsv_with_total(tmp_path, capsys):
    pred = tmp_path / "pred.jsonl"
    ref = tmp_path / "ref.jsonl"
    pred.write_text(json.dumps(_record()) + "\n", encoding="utf-8")
    ref.write_text(json.dumps(_record()) + "\n", encoding="utf-8")
    assert cli.main(["eval", "--pred", str(pred), "--ref", str(ref)]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert lines[0] == "video_id\twords\twer\tcer"
    assert lines[1].startswith("jNQXAC9IVRw\t2\t0.0000")
    assert lines[2].startswith("TOTAL")


def test_eval_fails_on_missing_hypothesis(tmp_path, capsys):
    pred = tmp_path / "pred.jsonl"
    ref = tmp_path / "ref.jsonl"
    pred.write_text("", encoding="utf-8")
    ref.write_text(json.dumps(_record()) + "\n", encoding="utf-8")
    assert cli.main(["eval", "--pred", str(pred), "--ref", str(ref)]) == 1
    assert "ytvtrans:" in capsys.readouterr().err


def test_doctor_reports_interpreter(capsys):
    assert cli.main(["doctor"]) == 0
    assert "python" in capsys.readouterr().out
