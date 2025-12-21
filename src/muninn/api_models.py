"""
Pydantic models for FastAPI request/response schemas.
"""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class TranscriptionSegmentResponse(BaseModel):
    """Response model for a single transcription segment."""

    start: float = Field(..., description="Start time in seconds")
    end: float = Field(..., description="End time in seconds")
    text: str = Field(..., description="Transcribed text")


class TranscriptionMetadataResponse(BaseModel):
    """Response model for transcription metadata."""

    language: str = Field(..., description="Detected language code")
    language_probability: float = Field(
        ..., description="Language detection confidence (0-1)"
    )
    duration: float = Field(..., description="Audio duration in seconds")
    processing_time: float = Field(..., description="Processing time in seconds")
    real_time_factor: float = Field(..., description="Real-time factor (RTF)")
    model: str = Field(..., description="Model used for transcription")
    device: str = Field(..., description="Device used (cpu/cuda)")
    compute_type: str = Field(..., description="Compute type used")


class TranscriptionResponse(BaseModel):
    """Response model for transcription endpoint."""

    text: str = Field(..., description="Full transcription text")
    segments: List[TranscriptionSegmentResponse] = Field(
        ..., description="List of transcription segments with timestamps"
    )
    metadata: TranscriptionMetadataResponse = Field(
        ..., description="Transcription metadata"
    )


class TranscriptionRequest(BaseModel):
    """Request model for transcription endpoint (query parameters)."""

    model: str = Field(
        default="base",
        description=(
            "Whisper model to use (tiny, base, small, medium, large-v3, large-v3-turbo)"
        ),
    )
    language: Optional[str] = Field(
        default="auto",
        description="Language code (auto for auto-detection, or ISO 639-1 code)",
    )
    task: Literal["transcribe", "translate"] = Field(
        default="transcribe",
        description="Task type: transcribe or translate to English",
    )
    device: Literal["cpu", "cuda"] = Field(
        default="cpu",
        description="Device to use for inference",
    )
    compute_type: Literal["int8", "float16", "float32"] = Field(
        default="int8",
        description="Compute type (int8=faster, float32=more precise)",
    )


class ExportRequest(BaseModel):
    """Request model for export endpoint."""

    segments: List[TranscriptionSegmentResponse] = Field(
        ..., description="Segments to export"
    )
    format: Literal["srt", "vtt", "txt", "json", "csv"] = Field(
        ..., description="Export format"
    )
    include_timestamps: bool = Field(
        default=False,
        description="Include timestamps in TXT format (only for txt format)",
    )
    metadata: Optional[TranscriptionMetadataResponse] = Field(
        default=None, description="Optional metadata for JSON export"
    )


class ExportResponse(BaseModel):
    """Response model for export endpoint."""

    content: str = Field(..., description="Exported content")
    format: str = Field(..., description="Export format used")
    content_type: str = Field(..., description="MIME type for the exported content")


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""

    status: str = Field(..., description="Service status")
    version: str = Field(..., description="Muninn version")


class ModelInfo(BaseModel):
    """Information about an available model."""

    name: str = Field(..., description="Model identifier")
    display_name: str = Field(..., description="Human-readable model name")
    description: str = Field(..., description="Model description")


class ModelsResponse(BaseModel):
    """Response model for models endpoint."""

    models: List[ModelInfo] = Field(..., description="List of available models")


class ErrorResponse(BaseModel):
    """Response model for errors."""

    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(default=None, description="Additional error details")
