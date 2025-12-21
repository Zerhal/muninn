"""
Unit tests for Muninn FastAPI endpoints.
"""

import io
import json
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from muninn.api import app
from muninn.core import TranscriptionSegment


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


@pytest.fixture
def mock_audio_file():
    """Create a mock audio file."""
    return ("test_audio.wav", io.BytesIO(b"fake audio content"), "audio/wav")


@pytest.fixture
def mock_segments():
    """Create mock transcription segments."""
    return [
        TranscriptionSegment(start=0.0, end=2.5, text="Hello world"),
        TranscriptionSegment(start=2.5, end=5.0, text="This is a test"),
    ]


@pytest.fixture
def mock_info():
    """Create mock transcription info."""
    info = MagicMock()
    info.language = "en"
    info.language_probability = 0.99
    info.duration = 5.0
    return info


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_list_models(client):
    """Test models listing endpoint."""
    response = client.get("/api/v1/models")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert len(data["models"]) > 0
    assert any(model["name"] == "base" for model in data["models"])


@patch("muninn.api._process_transcription_sync")
@patch("muninn.api.get_engine")
def test_transcribe_success(
    mock_get_engine, mock_process, client, mock_audio_file, mock_segments, mock_info
):
    """Test successful transcription."""
    # Mock the processing function to return a proper response
    from muninn.api_models import (
        TranscriptionMetadataResponse,
        TranscriptionResponse,
        TranscriptionSegmentResponse,
    )

    mock_process.return_value = TranscriptionResponse(
        text="Hello world This is a test",
        segments=[
            TranscriptionSegmentResponse(start=0.0, end=2.5, text="Hello world"),
            TranscriptionSegmentResponse(start=2.5, end=5.0, text="This is a test"),
        ],
        metadata=TranscriptionMetadataResponse(
            language="en",
            language_probability=0.99,
            duration=5.0,
            processing_time=1.0,
            real_time_factor=0.2,
            model="base",
            device="cpu",
            compute_type="int8",
        ),
    )

    # Mock file operations
    with patch("muninn.api.os.path.exists", return_value=True):
        with patch("muninn.api.tempfile.NamedTemporaryFile") as mock_temp:
            mock_file = MagicMock()
            mock_file.name = "/tmp/test.wav"
            mock_file.__enter__ = MagicMock(return_value=mock_file)
            mock_file.__exit__ = MagicMock(return_value=None)
            mock_temp.return_value = mock_file

            with patch("muninn.api.os.unlink"):
                # Mock queue operations
                with patch("muninn.api._transcription_queue.put") as mock_queue_put:
                    with patch("muninn.api._transcription_queue.get_nowait"):
                        mock_queue_put.return_value = None
                        response = client.post(
                            "/api/v1/transcribe",
                            files={"audio_file": mock_audio_file},
                            params={
                                "model": "base",
                                "language": "auto",
                                "task": "transcribe",
                                "device": "cpu",
                                "compute_type": "int8",
                            },
                        )

    assert response.status_code == 200
    data = response.json()
    assert "text" in data
    assert "segments" in data
    assert "metadata" in data
    assert len(data["segments"]) == 2
    assert data["metadata"]["language"] == "en"


@patch("muninn.api.get_engine")
def test_transcribe_invalid_task(mock_get_engine, client, mock_audio_file):
    """Test transcription with invalid task."""
    response = client.post(
        "/api/v1/transcribe",
        files={"audio_file": mock_audio_file},
        params={"task": "invalid"},
    )
    assert response.status_code == 400


@patch("muninn.api.get_engine")
def test_transcribe_invalid_device(mock_get_engine, client, mock_audio_file):
    """Test transcription with invalid device."""
    response = client.post(
        "/api/v1/transcribe",
        files={"audio_file": mock_audio_file},
        params={"device": "invalid"},
    )
    assert response.status_code == 400


@patch("muninn.api.get_engine")
def test_transcribe_file_too_large(mock_get_engine, client, mock_audio_file):
    """Test transcription with file too large."""
    # Create a large file mock
    large_file = ("test.wav", io.BytesIO(b"x" * (600 * 1024 * 1024)), "audio/wav")

    response = client.post(
        "/api/v1/transcribe",
        files={"audio_file": large_file},
    )
    assert response.status_code == 413


def test_export_srt(client):
    """Test export endpoint with SRT format."""
    request_data = {
        "segments": [
            {"start": 0.0, "end": 2.5, "text": "Hello world"},
            {"start": 2.5, "end": 5.0, "text": "This is a test"},
        ],
        "format": "srt",
    }

    response = client.post("/api/v1/export", json=request_data)
    assert response.status_code == 200
    data = response.json()
    assert "content" in data
    assert data["format"] == "srt"
    assert "1" in data["content"]
    assert "Hello world" in data["content"]


def test_export_vtt(client):
    """Test export endpoint with VTT format."""
    request_data = {
        "segments": [
            {"start": 0.0, "end": 2.5, "text": "Hello world"},
        ],
        "format": "vtt",
    }

    response = client.post("/api/v1/export", json=request_data)
    assert response.status_code == 200
    data = response.json()
    assert "WEBVTT" in data["content"]


def test_export_json(client):
    """Test export endpoint with JSON format."""
    request_data = {
        "segments": [
            {"start": 0.0, "end": 2.5, "text": "Hello world"},
        ],
        "format": "json",
        "metadata": {
            "language": "en",
            "language_probability": 0.99,
            "duration": 2.5,
            "processing_time": 1.0,
            "real_time_factor": 0.4,
            "model": "base",
            "device": "cpu",
            "compute_type": "int8",
        },
    }

    response = client.post("/api/v1/export", json=request_data)
    assert response.status_code == 200
    data = response.json()
    assert "content" in data
    content = json.loads(data["content"])
    assert "segments" in content
    assert "metadata" in content


def test_export_csv(client):
    """Test export endpoint with CSV format."""
    request_data = {
        "segments": [
            {"start": 0.0, "end": 2.5, "text": "Hello world"},
        ],
        "format": "csv",
    }

    response = client.post("/api/v1/export", json=request_data)
    assert response.status_code == 200
    data = response.json()
    assert "Start (s)" in data["content"]


def test_export_invalid_format(client):
    """Test export endpoint with invalid format."""
    request_data = {
        "segments": [
            {"start": 0.0, "end": 2.5, "text": "Hello world"},
        ],
        "format": "invalid",
    }

    response = client.post("/api/v1/export", json=request_data)
    # FastAPI returns 422 for Pydantic validation errors
    assert response.status_code == 422


def test_export_empty_segments(client):
    """Test export endpoint with empty segments."""
    request_data = {
        "segments": [],
        "format": "srt",
    }

    response = client.post("/api/v1/export", json=request_data)
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == ""


@patch("muninn.api._process_transcription_sync")
def test_transcribe_error_handling(mock_process, client, mock_audio_file):
    """Test error handling in transcription."""
    # Mock the processing function to raise HTTPException
    from fastapi import HTTPException

    mock_process.side_effect = HTTPException(
        status_code=400, detail="❌ Error: File not found"
    )

    # Mock file operations
    with patch("muninn.api.os.path.exists", return_value=True):
        with patch("muninn.api.tempfile.NamedTemporaryFile") as mock_temp:
            mock_file = MagicMock()
            mock_file.name = "/tmp/test.wav"
            mock_file.__enter__ = MagicMock(return_value=mock_file)
            mock_file.__exit__ = MagicMock(return_value=None)
            mock_temp.return_value = mock_file

            with patch("muninn.api.os.unlink"):
                # Mock queue operations
                with patch("muninn.api._transcription_queue.put") as mock_queue_put:
                    with patch("muninn.api._transcription_queue.get_nowait"):
                        mock_queue_put.return_value = None
                        response = client.post(
                            "/api/v1/transcribe",
                            files={"audio_file": mock_audio_file},
                        )

    assert response.status_code == 400
    data = response.json()
    assert "error" in data or "detail" in data
