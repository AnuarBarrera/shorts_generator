"""
Mock the heavy 'whisper' dependency at import time so tests can run
without installing openai-whisper (which requires PyTorch).
"""
import sys
from unittest.mock import MagicMock

sys.modules["whisper"] = MagicMock()
