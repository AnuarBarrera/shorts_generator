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


# --- score_window / score_windows tests ---

from shorts_generator import score_window, score_windows


def test_score_keyword_hit():
    score = score_window(0, 45, "Este es un consejo importante")
    assert score >= 2


def test_score_keyword_deduplication():
    score_double = score_window(0, 45, "consejo consejo")
    score_single = score_window(0, 45, "consejo")
    assert score_double == score_single


def test_score_multiple_keywords():
    score = score_window(0, 45, "un consejo sobre el error")
    assert score >= 4


def test_score_word_density_bonus():
    text = " ".join(["palabra"] * 120)
    score = score_window(0, 45, text)
    assert score >= 3


def test_score_hook_phrase_bonus():
    score = score_window(0, 45, "¿Cómo puedes mejorar esto")
    assert score >= 5


def test_score_hook_phrase_case_insensitive():
    score_lower = score_window(0, 45, "¿cómo puedes mejorar")
    score_upper = score_window(0, 45, "¿Cómo puedes mejorar")
    assert score_lower == score_upper


def test_score_duration_bonus():
    score_in = score_window(0, 45, "texto")
    score_out = score_window(0, 30, "texto")
    assert score_in > score_out


def test_score_windows_sorts_descending():
    windows = [(0, 45, "consejo error importante"), (100, 145, "texto sin keywords")]
    scored = score_windows(windows)
    assert scored[0][0] >= scored[1][0]


# --- select_clips tests ---

from shorts_generator import select_clips


def test_select_clips_basic():
    scored = [(10, 0, 45, "a"), (5, 60, 105, "b")]
    result = select_clips(scored)
    assert len(result) == 2


def test_select_clips_rejects_overlap():
    scored = [(10, 0, 45, "a"), (8, 20, 65, "b")]
    result = select_clips(scored)
    assert len(result) == 1
    assert result[0][1] == 0


def test_select_clips_enforces_gap():
    scored = [(10, 0, 45, "a"), (8, 48, 93, "b")]
    result = select_clips(scored)
    assert len(result) == 1


def test_select_clips_respects_max():
    scored = [(10 - i, i * 60, i * 60 + 45, f"text{i}") for i in range(10)]
    result = select_clips(scored, max_clips=5)
    assert len(result) == 5


def test_select_clips_returns_sorted_by_rank():
    scored = [(10, 0, 45, "a"), (5, 60, 105, "b")]
    result = select_clips(scored)
    assert result[0][0] == 10


# --- cut_clip tests ---

from shorts_generator import cut_clip


def test_cut_clip_calls_ffmpeg(tmp_path):
    output = str(tmp_path / "clip.mp4")
    mock_result = MagicMock(returncode=0, stderr="")
    with patch("subprocess.run", return_value=mock_result) as mock_run:
        cut_clip("input.mp4", 10.0, 55.0, output)
    call_args = mock_run.call_args[0][0]
    assert "ffmpeg" in call_args
    assert "-ss" in call_args
    assert "-to" in call_args
    assert "-c" in call_args
    assert "copy" in call_args
    assert "-y" in call_args


def test_cut_clip_ffmpeg_failure_raises(tmp_path):
    output = str(tmp_path / "clip.mp4")
    mock_result = MagicMock(returncode=1, stderr="some error")
    with patch("subprocess.run", return_value=mock_result):
        with pytest.raises(RuntimeError, match="some error"):
            cut_clip("input.mp4", 10.0, 55.0, output)


# --- generate_text tests ---

from shorts_generator import generate_text


def test_generate_text_titulo_from_first_sentence():
    result = generate_text(0, 45, "Este es el titulo. Y esta es la segunda oración.")
    assert result["titulo"] == "Este es el titulo"


def test_generate_text_titulo_truncated_to_60():
    long = "A" * 100
    result = generate_text(0, 45, long)
    assert len(result["titulo"]) <= 60


def test_generate_text_titulo_fallback_no_sentence():
    text = "Sin puntuacion aqui pero hay texto suficiente para el titulo"
    result = generate_text(0, 45, text)
    assert len(result["titulo"]) <= 60
    assert len(result["titulo"]) > 0


def test_generate_text_hook():
    result = generate_text(0, 45, "Uno dos tres cuatro cinco seis siete ocho")
    assert result["hook"] == "Uno dos tres cuatro cinco seis..."


def test_generate_text_hashtags_with_keywords():
    result = generate_text(0, 45, "un consejo sobre el error cometido")
    hashtags = result["hashtags"]
    assert "#shorts" in hashtags
    assert "#tiktok" in hashtags
    assert "#reels" in hashtags
    keyword_tags = [h for h in hashtags.split() if h not in ("#shorts", "#tiktok", "#reels")]
    assert len(keyword_tags) == 2


def test_generate_text_hashtags_fallback():
    result = generate_text(0, 45, "texto sin palabras clave especiales aqui")
    assert "#workshop" in result["hashtags"]
    assert "#aprendizaje" in result["hashtags"]


# --- transcribe tests ---

from shorts_generator import transcribe


def test_transcribe_returns_segments():
    mock_model = MagicMock()
    mock_model.transcribe.return_value = {
        "segments": [
            {"start": 0.0, "end": 10.0, "text": " Hola mundo"},
            {"start": 10.0, "end": 20.0, "text": " esto es un test"},
        ]
    }
    with patch("whisper.load_model", return_value=mock_model):
        segments = transcribe("fake.mp4")
    assert len(segments) == 2
    assert segments[0]["start"] == 0.0
    assert segments[0]["text"] == " Hola mundo"


def test_transcribe_uses_spanish():
    mock_model = MagicMock()
    mock_model.transcribe.return_value = {"segments": [
        {"start": 0.0, "end": 5.0, "text": "hola"}
    ]}
    with patch("whisper.load_model", return_value=mock_model):
        transcribe("fake.mp4")
    call_kwargs = mock_model.transcribe.call_args[1]
    assert call_kwargs.get("language") == "es"


# --- pipeline integration test ---

def test_main_full_pipeline(tmp_path):
    video = tmp_path / "video.mp4"
    video.write_bytes(b"fake")

    fake_segments = [
        {"start": 0.0, "end": 20.0, "text": "un consejo importante sobre el error"},
        {"start": 20.0, "end": 45.0, "text": "lo que nadie te dice sobre los resultados"},
        {"start": 45.0, "end": 90.0, "text": "texto de relleno sin keywords especiales aqui"},
    ]

    with patch("sys.argv", ["shorts_generator.py", str(video)]):
        with patch("shutil.which", return_value="/usr/bin/ffmpeg"):
            with patch("shorts_generator.transcribe", return_value=fake_segments):
                with patch("shorts_generator.cut_clip") as mock_cut:
                    with patch("os.makedirs"):
                        with patch("builtins.open", MagicMock()):
                            main()
    assert mock_cut.called
