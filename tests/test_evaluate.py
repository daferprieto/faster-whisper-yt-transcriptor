import pytest

from ytvtrans.evaluate import score_pair, score_records, summary


def _record(video_id, text):
    return {"page_content": text, "metadata": {"video_id": video_id}}


def test_identical_text_scores_zero():
    score = score_pair("Hola mundo", "hola, MUNDO.")
    assert score.wer == 0.0
    assert score.words == 2


def test_one_wrong_word_of_ten():
    score = score_pair("a b c d e f g h i j", "a b c d e f g h i x")
    assert score.wer == pytest.approx(0.1)


def test_extra_words_count_as_substitutions_or_insertions():
    assert score_pair("a b c", "a b c d e").wer > 0


def test_empty_reference_is_rejected():
    with pytest.raises(ValueError):
        score_pair("", "algo", "vid")


def test_score_records_matches_by_video_id():
    scores = score_records([_record("v1", "hola mundo")], [_record("v1", "hola mundo")])
    assert len(scores) == 1
    assert scores[0].video_id == "v1"


def test_score_records_rejects_missing_hypothesis():
    with pytest.raises(ValueError):
        score_records([], [_record("v1", "hola")])


def test_summary_weights_wer_by_reference_words():
    scores = score_records(
        [_record("v1", "a b"), _record("v2", "x y z w")],
        [_record("v1", "a b"), _record("v2", "x y z q")],
    )
    total = summary(scores)
    assert total["videos"] == 2
    assert total["words"] == 6
    assert total["wer"] == pytest.approx(1 / 6)
