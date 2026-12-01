import pytest

from ytvtrans.hotwords import load_hotwords
from ytvtrans.textnorm import normalize, words_per_minute


def test_load_hotwords_joins_terms_and_skips_comments(tmp_path):
    path = tmp_path / "terms.txt"
    path.write_text("# comentario\nKubernetes\n\ngRPC\n  OAuth  \n", encoding="utf-8")
    assert load_hotwords(path) == "Kubernetes, gRPC, OAuth"


def test_load_hotwords_rejects_empty_file(tmp_path):
    path = tmp_path / "terms.txt"
    path.write_text("# only a comment\n\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_hotwords(path)


def test_normalize_lowercases_and_drops_punctuation():
    assert normalize("Hola, ¿qué tal?\nPedido 20123456789.") == "hola qué tal pedido 20123456789"


def test_normalize_keeps_accents():
    assert normalize("Gestión de IMPORTACIONES") == "gestión de importaciones"


def test_words_per_minute_detects_implausible_rates():
    assert words_per_minute("uno dos tres cuatro", 2.0) == pytest.approx(120.0)
    assert words_per_minute("uno dos", 0) == 0.0
