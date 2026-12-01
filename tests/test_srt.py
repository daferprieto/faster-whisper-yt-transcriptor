from ytvtrans.srt import format_srt
from ytvtrans.transcript import Segment


def test_format_srt_writes_index_timestamp_and_text():
    segments = [Segment(0.0, 1.5, "Hola"), Segment(61.25, 62.0, "Chau")]
    assert format_srt(segments) == (
        "1\n00:00:00,000 --> 00:00:01,500\nHola\n\n"
        "2\n00:01:01,250 --> 00:01:02,000\nChau\n"
    )


def test_format_srt_handles_hours():
    assert "01:02:03,004" in format_srt([Segment(3723.004, 3724.0, "x")])


def test_clean_text_collapses_whitespace():
    from ytvtrans.transcript import Transcript

    assert Transcript("  uno\n dos   tres ").clean_text() == "uno dos tres"
