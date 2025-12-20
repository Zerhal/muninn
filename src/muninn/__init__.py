"""
Muninn - Local Audio Transcription
"""

from .core import MuninnEngine
from .ui import create_interface

__all__ = ["MuninnEngine", "create_interface"]

__version__ = "0.2.0"
