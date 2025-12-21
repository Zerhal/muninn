"""
FastAPI application for Muninn audio transcription service.
"""

import asyncio
import os
import tempfile
import time
from pathlib import Path
from typing import Literal, Optional, cast

from fastapi import FastAPI, File, HTTPException, UploadFile, status
from fastapi.responses import JSONResponse

from . import __version__
from .api_models import (
    ErrorResponse,
    ExportRequest,
    ExportResponse,
    HealthResponse,
    ModelInfo,
    ModelsResponse,
    TranscriptionMetadataResponse,
    TranscriptionRequest,
    TranscriptionResponse,
    TranscriptionSegmentResponse,
)
from .core import MuninnEngine
from .export import Segment, export_transcription

# Global engine instance (shared across requests)
_engine: Optional[MuninnEngine] = None
_engine_lock = asyncio.Lock()
_transcription_queue: asyncio.Queue[None] = asyncio.Queue(
    maxsize=10
)  # Limit concurrent transcriptions


def get_engine() -> MuninnEngine:
    """Get or create the global engine instance."""
    global _engine
    if _engine is None:
        _engine = MuninnEngine()
    return _engine


# FastAPI app instance
app = FastAPI(
    title="Muninn API",
    description="Local Audio Transcription Service powered by Faster-Whisper",
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.get("/api/v1/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return HealthResponse(status="healthy", version=__version__)


@app.get("/api/v1/models", response_model=ModelsResponse, tags=["Models"])
async def list_models():
    """List available Whisper models."""
    models = [
        ModelInfo(
            name="tiny",
            display_name="Tiny (Fast, less accurate)",
            description="Fastest model, ~1 GB RAM, good for quick tests",
        ),
        ModelInfo(
            name="base",
            display_name="Base (Balanced)",
            description=(
                "Balanced speed/accuracy, ~1 GB RAM, recommended for daily usage"
            ),
        ),
        ModelInfo(
            name="small",
            display_name="Small (Good trade-off)",
            description="Good balance, ~2 GB RAM",
        ),
        ModelInfo(
            name="medium",
            display_name="Medium (Precise)",
            description="More precise, ~5 GB RAM, good for important content",
        ),
        ModelInfo(
            name="large-v3",
            display_name="Large-v3 (Very precise)",
            description="Maximum precision, ~10 GB RAM",
        ),
        ModelInfo(
            name="large-v3-turbo",
            display_name="Large-v3-turbo (Fast & Precise)",
            description="Fast and precise, ~6 GB RAM, recommended",
        ),
    ]
    return ModelsResponse(models=models)


def _process_transcription_sync(
    audio_path: str, request: TranscriptionRequest
) -> TranscriptionResponse:
    """
    Process transcription synchronously (runs in thread pool).
    This function is called with the lock held.
    """
    engine = get_engine()

    # Determine language
    language = None if request.language == "auto" else request.language

    # Track processing time
    start_time = time.time()

    # Perform transcription
    text, info_str, status_msg = engine.transcribe(
        audio_path=audio_path,
        model_name=request.model,
        language=language or "auto",
        task=request.task,
        show_timestamps=False,
        device=request.device,
        compute_type=request.compute_type,
    )

    # Calculate processing time
    processing_time = time.time() - start_time

    # Check for errors
    if text.startswith("❌"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=text,
        )

    # Get segments and info
    segments = engine.get_last_segments()
    info = engine.get_last_info()

    if info is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Transcription completed but no info available",
        )

    # Calculate real-time factor
    rtf = processing_time / info.duration if info.duration > 0 else 0.0

    # Build response
    segment_responses = [
        TranscriptionSegmentResponse(start=seg.start, end=seg.end, text=seg.text)
        for seg in segments
    ]

    metadata = TranscriptionMetadataResponse(
        language=info.language,
        language_probability=info.language_probability,
        duration=info.duration,
        processing_time=processing_time,
        real_time_factor=rtf,
        model=request.model,
        device=request.device,
        compute_type=request.compute_type,
    )

    return TranscriptionResponse(
        text=text,
        segments=segment_responses,
        metadata=metadata,
    )


@app.post(
    "/api/v1/transcribe",
    response_model=TranscriptionResponse,
    status_code=status.HTTP_200_OK,
    tags=["Transcription"],
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        413: {"model": ErrorResponse, "description": "File too large"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def transcribe_audio(
    audio_file: UploadFile = File(..., description="Audio file to transcribe"),  # noqa: B008
    model: str = "base",
    language: str = "auto",
    task: str = "transcribe",
    device: str = "cpu",
    compute_type: str = "int8",
):
    """
    Transcribe an audio file.

    Supported audio formats: wav, mp3, m4a, flac, ogg, webm, etc.
    (Any format supported by FFmpeg)

    **Parameters:**
    - **audio_file**: Audio file to transcribe
    - **model**: Whisper model (tiny, base, small, medium, large-v3,
      large-v3-turbo)
    - **language**: Language code (auto for auto-detection, or ISO 639-1
      code like 'en', 'fr')
    - **task**: Task type - 'transcribe' or 'translate' (translate to English)
    - **device**: Device to use - 'cpu' or 'cuda'
    - **compute_type**: Compute type - 'int8' (faster), 'float16', or
      'float32' (more precise)
    """
    # Validate task
    if task not in ["transcribe", "translate"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid task: {task}. Must be 'transcribe' or 'translate'",
        )

    # Validate device
    if device not in ["cpu", "cuda"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid device: {device}. Must be 'cpu' or 'cuda'",
        )

    # Validate compute_type
    if compute_type not in ["int8", "float16", "float32"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Invalid compute_type: {compute_type}. "
                "Must be 'int8', 'float16', or 'float32'"
            ),
        )

    # Check file size (limit to 500MB)
    audio_file.file.seek(0, os.SEEK_END)
    file_size = audio_file.file.tell()
    audio_file.file.seek(0)
    max_size = 500 * 1024 * 1024  # 500MB
    if file_size > max_size:
        file_size_mb = file_size / 1024 / 1024
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"File too large: {file_size_mb:.2f}MB. Maximum size: 500MB",
        )

    # Create request object
    # Type casts are safe here because we validate the values above
    request = TranscriptionRequest(
        model=model,
        language=language,
        task=cast(Literal["transcribe", "translate"], task),
        device=cast(Literal["cpu", "cuda"], device),
        compute_type=cast(Literal["int8", "float16", "float32"], compute_type),
    )

    # Save uploaded file to temporary location
    temp_file = None
    try:
        # Get file extension
        file_ext = Path(audio_file.filename or "audio").suffix or ".tmp"

        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
            temp_file = tmp_file.name
            # Copy uploaded file content
            content = await audio_file.read()
            tmp_file.write(content)

        # Acquire queue slot (prevents too many concurrent transcriptions)
        try:
            await asyncio.wait_for(_transcription_queue.put(None), timeout=300.0)
        except asyncio.TimeoutError as err:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Service busy. Please try again later.",
            ) from err

        try:
            # Acquire lock and process transcription
            async with _engine_lock:
                # Run transcription in thread pool (CPU-bound operation)
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(
                    None, _process_transcription_sync, temp_file, request
                )
                return result
        finally:
            # Release queue slot
            try:
                _transcription_queue.get_nowait()
            except asyncio.QueueEmpty:
                pass

    except HTTPException:
        raise
    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Transcription failed: {str(err)}",
        ) from err
    finally:
        # Clean up temporary file
        if temp_file and os.path.exists(temp_file):
            try:
                os.unlink(temp_file)
            except Exception:
                pass


@app.post(
    "/api/v1/export",
    response_model=ExportResponse,
    tags=["Export"],
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
    },
)
async def export_transcription_format(request: ExportRequest):
    """
    Export transcription segments in various formats.

    **Supported formats:**
    - **srt**: SubRip subtitle format
    - **vtt**: WebVTT subtitle format
    - **txt**: Plain text (with optional timestamps)
    - **json**: JSON format with metadata
    - **csv**: CSV format for analysis
    """
    try:
        # Convert API segments to export segments
        export_segments = [
            Segment(seg.start, seg.end, seg.text) for seg in request.segments
        ]

        # Convert metadata if provided
        metadata = None
        if request.metadata:
            metadata = {
                "language": request.metadata.language,
                "language_probability": request.metadata.language_probability,
                "duration": request.metadata.duration,
            }

        # Export
        content = export_transcription(
            export_segments,
            request.format,
            include_timestamps=request.include_timestamps,
            metadata=metadata,
        )

        # Determine content type
        content_types = {
            "srt": "text/plain",
            "vtt": "text/vtt",
            "txt": "text/plain",
            "json": "application/json",
            "csv": "text/csv",
        }
        content_type = content_types.get(request.format, "text/plain")

        return ExportResponse(
            content=content,
            format=request.format,
            content_type=content_type,
        )

    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err
    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {str(err)}",
        ) from err


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.detail, "detail": None},
        )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Internal server error", "detail": str(exc)},
    )
