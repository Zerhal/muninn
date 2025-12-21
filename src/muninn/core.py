"""
Core logic for Muninn - Audio Transcription Service.
"""

import os
import time
from dataclasses import dataclass
from typing import Any, List, Optional, Tuple

from faster_whisper import WhisperModel


@dataclass
class TranscriptionSegment:
    """Lightweight segment storage for export."""

    start: float
    end: float
    text: str


class MuninnEngine:
    """
    Core engine for Muninn using Faster-Whisper.
    """

    def __init__(self) -> None:
        self._model: Optional[WhisperModel] = None
        self._model_name: Optional[str] = None
        self._last_segments: List[Any] = []
        self._last_info: Any = None

    def get_model(
        self, model_name: str = "base", device: str = "cpu", compute_type: str = "int8"
    ) -> WhisperModel:
        """
        Loads or returns the active Whisper model.
        """
        if self._model is None or self._model_name != model_name:
            print(f"⏳ Loading model '{model_name}' on {device} ({compute_type})...")
            self._model = WhisperModel(
                model_name,
                device=device,
                compute_type=compute_type,
                download_root="./models",
            )
            self._model_name = model_name
            print(f"✅ Model '{model_name}' loaded!")

        return self._model

    @staticmethod
    def format_timestamp(seconds: float) -> str:
        """Converts seconds to HH:MM:SS format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def transcribe(
        self,
        audio_path: str,
        model_name: str = "base",
        language: str = "auto",
        task: str = "transcribe",
        show_timestamps: bool = False,
        device: str = "cpu",
        compute_type: str = "int8",
    ) -> Tuple[str, str, str]:
        """
        Transcribes an audio file to text.

        Returns:
            Tuple[str, str, str]: (Transcription Text, Detailed Info, Status Message)
        """
        if not os.path.exists(audio_path):
            return "❌ Audio file not found.", "", ""

        start_time = time.time()

        try:
            model = self.get_model(model_name, device, compute_type)

            lang = None if language == "auto" else language

            # Transcription - optimized settings for speed
            segments, info = model.transcribe(
                audio_path,
                language=lang,
                task=task,
                beam_size=1,  # Reduced from 5 for faster processing
                best_of=1,  # Faster: only return best result
                temperature=0,  # Deterministic output, faster
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500),
                condition_on_previous_text=False,  # Faster: don't condition on previous
            )

            # Build result - optimized for performance
            segment_list = []
            text_parts = []

            # Single pass: collect segments and build text simultaneously
            for segment in segments:
                segment_text = segment.text.strip()
                # Store lightweight segment
                segment_list.append(
                    TranscriptionSegment(
                        start=segment.start, end=segment.end, text=segment_text
                    )
                )
                # Build text part (with or without timestamps)
                if show_timestamps:
                    start_str = self.format_timestamp(segment.start)
                    end_str = self.format_timestamp(segment.end)
                    text_parts.append(f"[{start_str} → {end_str}] {segment_text}")
                else:
                    text_parts.append(segment_text)

            # Store segments and info for export
            self._last_segments = segment_list
            self._last_info = info

            # Final text - use join() for efficiency
            transcription = (
                "\n".join(text_parts) if show_timestamps else " ".join(text_parts)
            )

            # Stats
            elapsed_time = time.time() - start_time
            audio_duration = info.duration
            rtf = elapsed_time / audio_duration if audio_duration > 0 else 0

            # Detailed Info
            infos = f"""📊 **Transcription Statistics**

🌍 **Detected Language**: {info.language} ({info.language_probability:.1%} confidence)
⏱️ **Audio Duration**: {self.format_timestamp(audio_duration)}
🚀 **Processing Time**: {elapsed_time:.2f}s
📈 **Real-Time Factor**: {rtf:.2f}x ({"faster" if rtf < 1 else "slower"} than real-time)
🤖 **Model**: {model_name}
💻 **Device**: {device} ({compute_type})
"""

            status_info = f"✅ Transcribed in {elapsed_time:.2f} seconds"

            return transcription, infos, status_info

        except Exception as e:
            self._last_segments = []
            self._last_info = None
            return f"❌ Error: {str(e)}", "", ""

    def get_last_segments(self) -> List[TranscriptionSegment]:
        """
        Returns the segments from the last transcription.

        Returns:
            List of TranscriptionSegment objects from the last transcription.
        """
        return self._last_segments

    def get_last_info(self) -> Any:
        """
        Returns the info from the last transcription.

        Returns:
            Info object from the last transcription.
        """
        return self._last_info
