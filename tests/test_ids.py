import pytest

from ytvtrans.ids import parse_video_id


@pytest.mark.parametrize(
    "url",
    [
        "https://www.youtube.com/watch?v=jNQXAC9IVRw",
        "https://youtube.com/watch?v=jNQXAC9IVRw&list=PL123",
        "https://youtu.be/jNQXAC9IVRw?t=42",
        "https://www.youtube.com/shorts/jNQXAC9IVRw",
        "https://www.youtube.com/embed/jNQXAC9IVRw",
        "youtube.com/watch?v=jNQXAC9IVRw",
        "jNQXAC9IVRw",
        "  jNQXAC9IVRw  ",
    ],
)
def test_parse_video_id_accepts_youtube_urls(url):
    assert parse_video_id(url) == "jNQXAC9IVRw"


@pytest.mark.parametrize(
    "value",
    ["https://vimeo.com/12345", "https://www.youtube.com/", "not a video"],
)
def test_parse_video_id_rejects_other_input(value):
    with pytest.raises(ValueError):
        parse_video_id(value)
