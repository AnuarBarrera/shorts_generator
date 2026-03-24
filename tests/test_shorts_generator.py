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
