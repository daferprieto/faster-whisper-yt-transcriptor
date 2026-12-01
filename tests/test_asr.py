import pytest

import ytvtrans.asr as asr
from ytvtrans.config import Config


class _Segment:
    def __init__(self, start, end, text):
        self.start, self.end, self.text = start, end, text


class _Info:
    language = "es"


class _Batched:
    def __init__(self, segments):
        self.segments = segments
        self.kwargs = None

    def transcribe(self, audio, **kwargs):
        self.kwargs = {"audio": audio, **kwargs}
        return iter(self.segments), _Info()


def _install(monkeypatch, segments):
    batched = _Batched(segments)
    monkeypatch.setattr(asr, "_load", lambda config: (object(), batched))
    return batched


def test_transcribe_maps_segments_and_metadata(monkeypatch):
    _install(monkeypatch, [_Segment(0.0, 1.0, " Hola "), _Segment(1.0, 2.0, "mundo")])
    transcript = asr.transcribe_audio("audio.m4a", Config(model="turbo", language="es"))
    assert transcript.text == "Hola mundo"
    assert transcript.language == "es"
    assert transcript.engine == "whisper"
    assert transcript.model == "turbo"
    assert [s.text for s in transcript.segments] == ["Hola", "mundo"]


def test_transcribe_drops_empty_segments(monkeypatch):
    _install(monkeypatch, [_Segment(0.0, 1.0, "  "), _Segment(1.0, 2.0, "texto")])
    transcript = asr.transcribe_audio("audio.m4a", Config())
    assert [s.text for s in transcript.segments] == ["texto"]


def test_transcribe_passes_the_accuracy_flags(monkeypatch):
    batched = _install(monkeypatch, [_Segment(0.0, 1.0, "x")])
    config = Config(language="es", beam_size=3, hotwords="Kubernetes, gRPC")
    asr.transcribe_audio("audio.m4a", config)
    assert batched.kwargs["vad_filter"] is True
    assert batched.kwargs["condition_on_previous_text"] is False
    assert batched.kwargs["word_timestamps"] is True
    assert batched.kwargs["hallucination_silence_threshold"] == pytest.approx(2.0)
    assert batched.kwargs["beam_size"] == 3
    assert batched.kwargs["hotwords"] == "Kubernetes, gRPC"


def test_transcribe_sends_none_hotwords_when_empty(monkeypatch):
    batched = _install(monkeypatch, [_Segment(0.0, 1.0, "x")])
    asr.transcribe_audio("audio.m4a", Config(hotwords=""))
    assert batched.kwargs["hotwords"] is None


def test_load_builds_the_batched_pipeline(monkeypatch):
    import sys
    import types

    created = {}

    class _Model:
        def __init__(self, name, **kwargs):
            created["name"] = name
            created.update(kwargs)

    class _Batched:
        def __init__(self, model):
            created["batched"] = model

    fake = types.SimpleNamespace(WhisperModel=_Model, BatchedInferencePipeline=_Batched)
    monkeypatch.setitem(sys.modules, "faster_whisper", fake)
    monkeypatch.setattr(asr, "_MODELS", {})
    asr._load(Config(model="tiny", device="cpu", compute_type="int8", cpu_threads=2))
    assert created["name"] == "tiny"
    assert (created["device"], created["compute_type"], created["cpu_threads"]) == ("cpu", "int8", 2)
    assert isinstance(created["batched"], _Model)


def test_load_reuses_the_cached_model(monkeypatch):
    calls = []

    class _Model:
        def __init__(self, name, **kwargs):
            calls.append(name)

    class _Batched:
        def __init__(self, model):
            pass

    import sys
    import types

    fake = types.SimpleNamespace(WhisperModel=_Model, BatchedInferencePipeline=_Batched)
    monkeypatch.setitem(sys.modules, "faster_whisper", fake)
    monkeypatch.setattr(asr, "_MODELS", {})
    asr._load(Config(model="tiny"))
    asr._load(Config(model="tiny"))
    assert calls == ["tiny"]
