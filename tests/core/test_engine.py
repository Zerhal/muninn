"""
Unit tests for Muninn Engine.
"""

from unittest.mock import MagicMock, patch

import pytest

from muninn.core import MuninnEngine, TranscriptionSegment


@pytest.fixture
def engine():
    return MuninnEngine()


def test_format_timestamp(engine):
    assert engine.format_timestamp(3661) == "01:01:01"
    assert engine.format_timestamp(65) == "00:01:05"
    assert engine.format_timestamp(0) == "00:00:00"


@patch("muninn.core.WhisperModel")
def test_get_model(mock_whisper, engine):
    # Test loading
    model = engine.get_model("tiny", device="cpu")
    mock_whisper.assert_called_once()
    assert model == mock_whisper.return_value

    # Test caching
    model2 = engine.get_model("tiny", device="cpu")
    assert mock_whisper.call_count == 1  # Should not call again
    assert model2 == model

    # Test reloading
    engine.get_model("base", device="cpu")
    assert mock_whisper.call_count == 2


@patch("muninn.core.os.path.exists")
def test_transcribe_file_not_found(mock_exists, engine):
    mock_exists.return_value = False
    result, _, _ = engine.transcribe("fake.wav")
    assert "Audio file not found" in result


@patch("muninn.core.os.path.exists")
@patch("muninn.core.WhisperModel")
def test_transcribe_success(mock_whisper, mock_exists, engine):
    mock_exists.return_value = True

    # Mocking the transcribe return
    mock_segment = MagicMock()
    mock_segment.start = 0.0
    mock_segment.end = 2.0
    mock_segment.text = "Hello world"

    mock_info = MagicMock()
    mock_info.duration = 2.0
    mock_info.language = "en"
    mock_info.language_probability = 0.99

    mock_model = mock_whisper.return_value
    mock_model.transcribe.return_value = ([mock_segment], mock_info)

    text, info, status = engine.transcribe("test.wav", model_name="tiny")

    assert "Hello world" in text
    assert "099.0%" in info or "99.0%" in info  # Floating point formatting check
    assert "Transcribed" in status

    # Test that segments are stored correctly
    segments = engine.get_last_segments()
    assert len(segments) == 1
    assert isinstance(segments[0], TranscriptionSegment)
    assert segments[0].start == 0.0
    assert segments[0].end == 2.0
    assert segments[0].text == "Hello world"
