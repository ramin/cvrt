from cvrt.ffmpeg import parse_ffmpeg_time


def test_parse_ffmpeg_time_valid_value() -> None:
    assert parse_ffmpeg_time("01:02:03.50") == 3723.5


def test_parse_ffmpeg_time_missing_or_invalid_value() -> None:
    assert parse_ffmpeg_time("") is None
    assert parse_ffmpeg_time("N/A") is None
    assert parse_ffmpeg_time("bad-value") is None
