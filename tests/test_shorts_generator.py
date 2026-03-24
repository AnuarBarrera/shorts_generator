# tests/test_shorts_generator.py
import pytest
import sys
from unittest.mock import patch, MagicMock
from shorts_generator import main


def test_main_missing_file_exits(tmp_path):
    fake_path = str(tmp_path / "nonexistent.mp4")
    with patch("sys.argv", ["shorts_generator.py", fake_path]):
        with pytest.raises(SystemExit) as exc:
            main()
    assert exc.value.code == 1


def test_main_ffmpeg_missing_exits(tmp_path):
    video = tmp_path / "video.mp4"
    video.write_bytes(b"fake")
    with patch("sys.argv", ["shorts_generator.py", str(video)]):
        with patch("shutil.which", return_value=None):
            with pytest.raises(SystemExit) as exc:
                main()
    assert exc.value.code == 1


# --- build_windows tests ---

from shorts_generator import build_windows


def make_seg(start, end, text="hola"):
    return {"start": start, "end": end, "text": text}


def test_build_windows_basic():
    segs = [make_seg(0, 15), make_seg(15, 30), make_seg(30, 45)]
    windows = build_windows(segs)
    assert len(windows) == 1
    start, end, text = windows[0]
    assert start == 0
    assert end == 45


def test_build_windows_skips_short():
    segs = [make_seg(0, 10)]
    windows = build_windows(segs)
    assert windows == []


def test_build_windows_single_long_segment():
    segs = [make_seg(0, 60)]
    windows = build_windows(segs)
    assert len(windows) == 1
    assert windows[0][0] == 0
    assert windows[0][1] == 60


def test_build_windows_stops_before_exceeding_max():
    segs = [make_seg(0, 30), make_seg(30, 60)]
    windows = build_windows(segs)
    assert len(windows) == 2
    assert windows[0] == (0, 30, "hola")
    assert windows[1] == (30, 60, "hola")


def test_build_windows_concatenates_text():
    segs = [make_seg(0, 20, "hola"), make_seg(20, 40, " mundo")]
    windows = build_windows(segs)
    assert len(windows) == 1
    assert "hola" in windows[0][2]
    assert "mundo" in windows[0][2]
