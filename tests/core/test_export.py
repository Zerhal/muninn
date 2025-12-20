"""
Unit tests for Muninn Export functionality.
"""

import pytest

from muninn.export import (
    Segment,
    export_csv,
    export_json,
    export_srt,
    export_txt,
    export_transcription,
    export_vtt,
    format_timestamp_srt,
    format_timestamp_vtt,
)


def test_format_timestamp_srt():
    """Test SRT timestamp formatting."""
    assert format_timestamp_srt(0.0) == "00:00:00,000"
    assert format_timestamp_srt(65.5) == "00:01:05,500"
    assert format_timestamp_srt(3661.123) == "01:01:01,123"
    assert format_timestamp_srt(123.456) == "00:02:03,456"


def test_format_timestamp_vtt():
    """Test VTT timestamp formatting."""
    assert format_timestamp_vtt(0.0) == "00:00:00.000"
    assert format_timestamp_vtt(65.5) == "00:01:05.500"
    assert format_timestamp_vtt(3661.123) == "01:01:01.123"
    assert format_timestamp_vtt(123.456) == "00:02:03.456"


def test_export_srt():
    """Test SRT export format."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
        Segment(2.5, 5.0, "This is a test"),
    ]

    result = export_srt(segments)

    assert "1" in result
    assert "00:00:00,000 --> 00:00:02,500" in result
    assert "Hello world" in result
    assert "2" in result
    assert "00:00:02,500 --> 00:00:05,000" in result
    assert "This is a test" in result


def test_export_vtt():
    """Test VTT export format."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
        Segment(2.5, 5.0, "This is a test"),
    ]

    result = export_vtt(segments)

    assert "WEBVTT" in result
    assert "00:00:00.000 --> 00:00:02.500" in result
    assert "Hello world" in result
    assert "00:00:02.500 --> 00:00:05.000" in result
    assert "This is a test" in result


def test_export_txt_without_timestamps():
    """Test TXT export without timestamps."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
        Segment(2.5, 5.0, "This is a test"),
    ]

    result = export_txt(segments, include_timestamps=False)

    assert result == "Hello world This is a test"


def test_export_txt_with_timestamps():
    """Test TXT export with timestamps."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
        Segment(2.5, 5.0, "This is a test"),
    ]

    result = export_txt(segments, include_timestamps=True)

    assert "[00:00:00:000 --> 00:00:02:500]" in result
    assert "Hello world" in result
    assert "[00:00:02:500 --> 00:00:05:000]" in result
    assert "This is a test" in result


def test_export_json():
    """Test JSON export format."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
        Segment(2.5, 5.0, "This is a test"),
    ]

    result = export_json(segments)

    assert '"start": 0.0' in result
    assert '"end": 2.5' in result
    assert '"text": "Hello world"' in result
    assert '"text": "This is a test"' in result


def test_export_json_with_metadata():
    """Test JSON export format with metadata."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
    ]

    metadata = {"language": "en", "duration": 2.5}

    result = export_json(segments, metadata=metadata)

    assert '"metadata"' in result
    assert '"language": "en"' in result
    assert '"duration": 2.5' in result


def test_export_csv():
    """Test CSV export format."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
        Segment(2.5, 5.0, "This is a test"),
    ]

    result = export_csv(segments)

    assert "Start (s)" in result
    assert "End (s)" in result
    assert "Duration (s)" in result
    assert "Text" in result
    assert "0.0" in result
    assert "2.5" in result
    assert "5.0" in result
    assert "Hello world" in result
    assert "This is a test" in result


def test_export_transcription_srt():
    """Test export_transcription function with SRT format."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
    ]

    result = export_transcription(segments, "srt")

    assert "1" in result
    assert "00:00:00,000 --> 00:00:02,500" in result
    assert "Hello world" in result


def test_export_transcription_vtt():
    """Test export_transcription function with VTT format."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
    ]

    result = export_transcription(segments, "vtt")

    assert "WEBVTT" in result
    assert "00:00:00.000 --> 00:00:02.500" in result


def test_export_transcription_txt():
    """Test export_transcription function with TXT format."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
    ]

    result = export_transcription(segments, "txt", include_timestamps=False)

    assert result == "Hello world"


def test_export_transcription_json():
    """Test export_transcription function with JSON format."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
    ]

    metadata = {"language": "en"}

    result = export_transcription(segments, "json", metadata=metadata)

    assert '"start": 0.0' in result
    assert '"metadata"' in result


def test_export_transcription_csv():
    """Test export_transcription function with CSV format."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
    ]

    result = export_transcription(segments, "csv")

    assert "Start (s)" in result
    assert "Hello world" in result


def test_export_transcription_invalid_format():
    """Test export_transcription function with invalid format."""
    segments = [
        Segment(0.0, 2.5, "Hello world"),
    ]

    with pytest.raises(ValueError, match="Unsupported format"):
        export_transcription(segments, "invalid_format")


def test_segment_class():
    """Test Segment class initialization."""
    segment = Segment(0.0, 2.5, "  Hello world  ")

    assert segment.start == 0.0
    assert segment.end == 2.5
    assert segment.text == "Hello world"  # Should be stripped


def test_export_empty_segments():
    """Test export functions with empty segments list."""
    segments = []

    assert export_srt(segments) == ""
    assert export_vtt(segments) == "WEBVTT\n"
    assert export_txt(segments) == ""
    assert export_json(segments) == '{\n  "segments": []\n}'
    # CSV output may have different line endings on different platforms
    csv_output = export_csv(segments)
    assert csv_output.startswith("Start (s),End (s),Duration (s),Text")
    assert csv_output.endswith(("\n", "\r\n"))

