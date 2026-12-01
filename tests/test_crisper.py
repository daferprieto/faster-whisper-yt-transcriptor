import sys
import types

import ytvtrans.crisper as crisper
from ytvtrans.config import Config


class _Result:
    text = " texto con formato "


class _Model:
    def __init__(self, name, **kwargs):
        self.name = name
        self.kwargs = None

    def transcribe(self, path, **kwargs):
        self.kwargs = {"path": path, **kwargs}
        return _Result()


def _install(monkeypatch):
    models = []

    def _factory(name, **kwargs):
        model = _Model(name, **kwargs)
        models.append(model)
        return model

    monkeypatch.setitem(sys.modules, "crisperwhisper", types.SimpleNamespace(CrisperWhisperModel=_factory))
    monkeypatch.setattr(crisper, "_MODELS", {})
    return models


def test_transcribe_returns_intended_text(monkeypatch):
    _install(monkeypatch)
    transcript = crisper.transcribe_audio("audio.m4a", Config(model="large", language="es"))
    assert transcript.text == " texto con formato "
    assert (transcript.engine, transcript.model, transcript.language) == ("crisper", "large", "es")
    assert transcript.segments == []


def test_transcribe_passes_language_and_reuses_the_model(monkeypatch):
    models = _install(monkeypatch)
    crisper.transcribe_audio("a.m4a", Config(model="turbo", language="es"))
    crisper.transcribe_audio("b.m4a", Config(model="turbo", language="es"))
    assert len(models) == 1
    assert models[0].kwargs["language"] == "es"
