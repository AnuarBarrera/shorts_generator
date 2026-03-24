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
    pass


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
    pass


def score_windows(windows: list[tuple]) -> list[tuple]:
    pass


def select_clips(scored_windows: list[tuple], max_clips: int = MAX_CLIPS) -> list[tuple]:
    pass


def cut_clip(input_path: str, start: float, end: float, output_path: str) -> None:
    pass


def generate_text(start: float, end: float, text: str) -> dict:
    pass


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

    # Placeholder — rest of pipeline goes here
    print("Validation passed. Pipeline not yet implemented.")


if __name__ == "__main__":
    main()
