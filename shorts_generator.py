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
    pass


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
    pass


if __name__ == "__main__":
    main()
