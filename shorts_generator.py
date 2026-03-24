#!/usr/bin/env python3
"""
shorts_generator.py — Transcribe a video and generate YouTube Shorts clips.

Usage:
    python shorts_generator.py <video_path>
"""

import argparse
import os
import re
import shutil
import subprocess
import sys

import whisper


KEYWORDS = {
    "clave", "importante", "tip", "aprende", "error",
    "nunca", "siempre", "secreto", "resultado", "ejemplo",
    "consejo", "truco",
}

HOOK_PHRASES = [
    "¿cómo", "la razón", "lo que nadie", "el problema", "esto es", "te voy a"
]

MAX_CLIPS = 5
TARGET_MIN = 40.0
TARGET_MAX = 55.0
MIN_WINDOW = 15.0
MIN_GAP = 5.0
WORD_DENSITY_THRESHOLD = 2.5


def transcribe(video_path: str) -> list[dict]:
    print("Transcribing with Whisper (this may take 5–15 minutes)...")
    model = whisper.load_model("small")
    result = model.transcribe(video_path, language="es")
    return result["segments"]


def build_windows(segments: list[dict]) -> list[tuple]:
    windows = []
    i = 0
    while i < len(segments):
        start = segments[i]["start"]
        end = segments[i]["end"]
        text = segments[i]["text"]
        duration = end - start

        # Single segment exceeds TARGET_MAX → use as-is
        if duration > TARGET_MAX:
            windows.append((start, end, text))
            i += 1
            continue

        # Accumulate segments until we hit TARGET_MAX
        j = i + 1
        while j < len(segments):
            next_duration = segments[j]["end"] - start
            if next_duration > TARGET_MAX:
                break
            end = segments[j]["end"]
            text += segments[j]["text"]
            duration = end - start
            j += 1

        if duration >= MIN_WINDOW:
            windows.append((start, end, text))

        i = j if j > i + 1 else i + 1

    return windows


def score_window(start: float, end: float, text: str) -> int:
    score = 0
    duration = end - start
    text_lower = text.lower()
    words = text_lower.split()

    # Keyword scoring (deduplicated)
    found_keywords = {kw for kw in KEYWORDS if kw in text_lower}
    score += len(found_keywords) * 2

    # Word density
    if duration > 0 and len(words) / duration > WORD_DENSITY_THRESHOLD:
        score += 3

    # Hook phrase in first 10 words
    first_ten = " ".join(words[:10])
    for phrase in HOOK_PHRASES:
        if phrase in first_ten:
            score += 5
            break  # only one hook bonus per window

    # Duration sweet spot
    if TARGET_MIN <= duration <= TARGET_MAX:
        score += 1

    return score


def score_windows(windows: list[tuple]) -> list[tuple]:
    scored = []
    for start, end, text in windows:
        s = score_window(start, end, text)
        scored.append((s, start, end, text))
    return sorted(scored, key=lambda x: x[0], reverse=True)


def select_clips(scored_windows: list[tuple], max_clips: int = MAX_CLIPS) -> list[tuple]:
    accepted = []
    for window in scored_windows:
        score, start, end = window[0], window[1], window[2]
        overlaps = False
        for _, acc_start, acc_end, _ in accepted:
            # Check overlap: intervals share any time
            if start < acc_end and end > acc_start:
                overlaps = True
                break
            # Check gap: must be >= MIN_GAP seconds apart
            if abs(start - acc_end) < MIN_GAP or abs(acc_start - end) < MIN_GAP:
                overlaps = True
                break
        if not overlaps:
            accepted.append(window)
        if len(accepted) >= max_clips:
            break
    return accepted


def cut_clip(input_path: str, start: float, end: float, output_path: str) -> None:
    cmd = [
        "ffmpeg",
        "-i", input_path,
        "-ss", str(start),
        "-to", str(end),
        "-c", "copy",
        "-y",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr)


def generate_text(start: float, end: float, text: str) -> dict:
    # Titulo
    parts = re.split(r"[.?!]", text)
    titulo = ""
    for part in parts:
        stripped = part.strip()
        if len(stripped) >= 10:
            titulo = stripped[:60]
            break
    if not titulo:
        titulo = text.strip()[:60]

    # Hook
    words = text.split()
    hook = " ".join(words[:6]) + "..."

    # Hashtags
    text_lower = text.lower()
    found_keywords = [kw for kw in KEYWORDS if kw in text_lower]
    fixed_tags = "#shorts #tiktok #reels"
    if len(found_keywords) >= 2:
        extra = " ".join(f"#{kw}" for kw in found_keywords[:2])
    else:
        extra = "#workshop #aprendizaje"
    hashtags = f"{fixed_tags} {extra}"

    return {"titulo": titulo, "hook": hook, "hashtags": hashtags}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate YouTube Shorts clips from a video."
    )
    parser.add_argument("video_path", help="Path to the input video file")
    args = parser.parse_args()

    if not os.path.isfile(args.video_path):
        print(f"Error: file '{args.video_path}' not found.")
        sys.exit(1)

    if shutil.which("ffmpeg") is None:
        print("Error: ffmpeg not found. Install it with: sudo apt install ffmpeg")
        sys.exit(1)

    # Transcribe
    segments = transcribe(args.video_path)
    if not segments:
        print("Error: transcript is empty. Check the video has audio.")
        sys.exit(1)

    # Build, score, select
    windows = build_windows(segments)
    scored = score_windows(windows)
    clips = select_clips(scored)

    if len(clips) < 3:
        print(f"Notice: only {len(clips)} clip(s) found.")

    # Create output dir
    try:
        os.makedirs("clips", exist_ok=True)
    except PermissionError:
        print("Error: cannot write to clips/ directory.")
        sys.exit(1)

    # Cut clips and write text files
    for rank, (score, start, end, text) in enumerate(clips, start=1):
        mm = int(start) // 60
        ss = int(start) % 60
        stem = f"clip_{rank:02d}_{mm:02d}m{ss:02d}s"
        mp4_path = os.path.join("clips", f"{stem}.mp4")
        txt_path = os.path.join("clips", f"{stem}.txt")

        print(f"[{rank}/{len(clips)}] Cutting {stem} (score={score})...")
        try:
            cut_clip(args.video_path, start, end, mp4_path)
        except RuntimeError as e:
            print(f"Error cutting clip: {e}")
            continue

        info = generate_text(start, end, text)
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(f"Titulo: {info['titulo']}\n\n")
            f.write(f"Hook: {info['hook']}\n\n")
            f.write(f"Hashtags: {info['hashtags']}\n")

        print(f"  Saved: {mp4_path}")
        print(f"  Text:  {txt_path}")

    print(f"\nDone. {len(clips)} clip(s) saved to clips/")


if __name__ == "__main__":
    main()
