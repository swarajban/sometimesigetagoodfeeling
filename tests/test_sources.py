"""Output size and rate follow the footage; a session note keys the score cache without touching existing keys."""

from goodfeeling.pipeline.run import output_size
from goodfeeling.pipeline.score import cache_key
from goodfeeling.schemas.segment import Segment, SegmentSignals


def test_output_never_upscales_and_keeps_4_3():
    assert output_size("1080", "landscape") == (1920, 1080)
    assert output_size("4k", "landscape", (3840, 2160)) == (3840, 2160)
    assert output_size("4k", "landscape", (1920, 1080)) == (1920, 1080)
    assert output_size("4k", "landscape", (1440, 1080)) == (1440, 1080)
    assert output_size("1080", "landscape", (3840, 2880)) == (1440, 1080)
    assert output_size("1080", "reel", (1440, 1080)) == (1080, 1920)


def test_high_frame_rates_divide_down_to_60():
    from goodfeeling.pipeline import run

    class Clip:
        def __init__(self, fps):
            self.fps, self.width, self.height, self.duration_s = fps, 1440, 1080, 10.0

    for fps, out in (((100, 1), (50, 1)), ((120000, 1001), (60000, 1001)), ((60000, 1001), (60000, 1001))):
        assert run.dominant_fps([(None, Clip(fps), None)]) == out


def test_session_note_changes_only_noted_cache_keys():
    seg = Segment(id="c01s01", clip="c01", flight=1, start=0, end=100, kind="flight", signals=SegmentSignals())
    plain = cache_key("fp", seg, "m")
    assert cache_key("fp", seg, "m", "") == cache_key("fp", seg, "m", "   ") == plain
    assert cache_key("fp", seg, "m", "family") != plain
