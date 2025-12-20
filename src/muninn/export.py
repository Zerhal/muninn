"""
Export functionality for Muninn transcriptions.
"""

from typing import Any, Dict, List


class Segment:
    """Represents a transcription segment with timestamps."""

    def __init__(self, start: float, end: float, text: str) -> None:
        self.start = start
        self.end = end
        self.text = text.strip()


def format_timestamp_srt(seconds: float) -> str:
    """Converts seconds to SRT timestamp format (HH:MM:SS,mmm)."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def format_timestamp_vtt(seconds: float) -> str:
    """Converts seconds to VTT timestamp format (HH:MM:SS.mmm)."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"


def export_srt(segments: List[Segment]) -> str:
    """
    Exports segments to SRT (SubRip) format.

    Args:
        segments: List of Segment objects with start, end, and text.

    Returns:
        SRT formatted string.
    """
    srt_lines = []
    for i, segment in enumerate(segments, start=1):
        start_time = format_timestamp_srt(segment.start)
        end_time = format_timestamp_srt(segment.end)
        srt_lines.append(f"{i}")
        srt_lines.append(f"{start_time} --> {end_time}")
        srt_lines.append(segment.text)
        srt_lines.append("")  # Empty line between subtitles

    return "\n".join(srt_lines)


def export_vtt(segments: List[Segment]) -> str:
    """
    Exports segments to VTT (WebVTT) format.

    Args:
        segments: List of Segment objects with start, end, and text.

    Returns:
        VTT formatted string.
    """
    vtt_lines = ["WEBVTT", ""]
    for segment in segments:
        start_time = format_timestamp_vtt(segment.start)
        end_time = format_timestamp_vtt(segment.end)
        vtt_lines.append(f"{start_time} --> {end_time}")
        vtt_lines.append(segment.text)
        vtt_lines.append("")  # Empty line between subtitles

    return "\n".join(vtt_lines)


def export_txt(segments: List[Segment], include_timestamps: bool = False) -> str:
    """
    Exports segments to plain text format.

    Args:
        segments: List of Segment objects with start, end, and text.
        include_timestamps: Whether to include timestamps in the output.

    Returns:
        Plain text string.
    """
    if include_timestamps:
        lines = []
        for segment in segments:
            start = format_timestamp_srt(segment.start).replace(",", ":")
            end = format_timestamp_srt(segment.end).replace(",", ":")
            lines.append(f"[{start} --> {end}] {segment.text}")
        return "\n".join(lines)
    else:
        return " ".join(segment.text for segment in segments)


def export_json(segments: List[Segment], metadata: Dict[str, Any] | None = None) -> str:
    """
    Exports segments to JSON format with optional metadata.

    Args:
        segments: List of Segment objects with start, end, and text.
        metadata: Optional dictionary with additional metadata.

    Returns:
        JSON formatted string.
    """
    import json

    data: Dict[str, Any] = {
        "segments": [
            {
                "start": segment.start,
                "end": segment.end,
                "text": segment.text,
            }
            for segment in segments
        ]
    }

    if metadata:
        data["metadata"] = metadata

    return json.dumps(data, indent=2, ensure_ascii=False)


def export_csv(segments: List[Segment]) -> str:
    """
    Exports segments to CSV format.

    Args:
        segments: List of Segment objects with start, end, and text.

    Returns:
        CSV formatted string.
    """
    import csv
    from io import StringIO

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Start (s)", "End (s)", "Duration (s)", "Text"])

    for segment in segments:
        duration = segment.end - segment.start
        writer.writerow([segment.start, segment.end, duration, segment.text])

    return output.getvalue()


def export_transcription(
    segments: List[Segment],
    format_type: str,
    include_timestamps: bool = False,
    metadata: Dict[str, Any] | None = None,
) -> str:
    """
    Main export function that routes to the appropriate format exporter.

    Args:
        segments: List of Segment objects with start, end, and text.
        format_type: Export format ('srt', 'vtt', 'txt', 'json', 'csv').
        include_timestamps: For TXT format, whether to include timestamps.
        metadata: Optional metadata for JSON export.

    Returns:
        Formatted string in the requested format.

    Raises:
        ValueError: If format_type is not supported.
    """
    format_type = format_type.lower()

    if format_type == "srt":
        return export_srt(segments)
    elif format_type == "vtt":
        return export_vtt(segments)
    elif format_type == "txt":
        return export_txt(segments, include_timestamps=include_timestamps)
    elif format_type == "json":
        return export_json(segments, metadata=metadata)
    elif format_type == "csv":
        return export_csv(segments)
    else:
        raise ValueError(
            f"Unsupported format: {format_type}. "
            f"Supported formats: srt, vtt, txt, json, csv"
        )

