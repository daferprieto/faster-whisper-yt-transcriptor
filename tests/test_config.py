import ytvtrans.config as config_module
from ytvtrans.config import Config


def test_cpu_defaults_to_int8(monkeypatch):
    monkeypatch.setattr(config_module, "_has_cuda", lambda: False)
    assert Config().resolved_device() == "cpu"
    assert Config().resolved_compute_type() == "int8"


def test_cuda_defaults_to_float16(monkeypatch):
    monkeypatch.setattr(config_module, "_has_cuda", lambda: True)
    assert Config().resolved_device() == "cuda"
    assert Config().resolved_compute_type() == "float16"


def test_explicit_values_win(monkeypatch):
    monkeypatch.setattr(config_module, "_has_cuda", lambda: True)
    assert Config(device="cpu", compute_type="int8_float16").resolved_compute_type() == "int8_float16"
    assert Config(device="cpu").resolved_device() == "cpu"


def test_missing_ctranslate2_means_cpu(monkeypatch):
    monkeypatch.setitem(__import__("sys").modules, "ctranslate2", None)
    assert config_module._has_cuda() is False
