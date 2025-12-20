"""
User Interface for Muninn.
"""

import gradio as gr

from .core import MuninnEngine
from .export import Segment, export_transcription


def create_interface(engine: MuninnEngine) -> gr.Blocks:
    """Creates the Gradio interface for Muninn."""

    def transcribe_wrapper(audio, model, lang, task, timestamps, device, compute):
        return engine.transcribe(audio, model, lang, task, timestamps, device, compute)

    def export_wrapper(format_type: str, include_timestamps: bool = False) -> str:
        """Wrapper function for exporting transcription."""
        segments = engine.get_last_segments()
        if not segments:
            return (
                "❌ No transcription available. "
                "Please transcribe an audio file first."
            )

        # Convert segments to Segment objects
        export_segments = [
            Segment(segment.start, segment.end, segment.text) for segment in segments
        ]

        # Get metadata if available
        info = engine.get_last_info()
        metadata = None
        if info:
            metadata = {
                "language": info.language,
                "language_probability": info.language_probability,
                "duration": info.duration,
            }

        try:
            return export_transcription(
                export_segments,
                format_type,
                include_timestamps=include_timestamps,
                metadata=metadata,
            )
        except Exception as e:
            return f"❌ Export error: {str(e)}"

    with gr.Blocks(title="Muninn - Audio Transcription") as app:
        gr.Markdown("""
        # 🦅 Muninn
        
        **Local Audio Transcription** powered by [Faster-Whisper](https://github.com/SYSTRAN/faster-whisper)
        
        *"Muninn listens, remembers, and reports."*
        
        ✅ 100% Local (No API) | ✅ Private | ✅ 99+ Languages
        """)

        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### 📤 Audio Input")

                audio_input = gr.Audio(
                    label="Upload Audio File",
                    type="filepath",
                    sources=["upload", "microphone"],
                )

                gr.Markdown("### ⚙️ Configuration")

                model_dropdown = gr.Dropdown(
                    choices=[
                        ("🐇 Tiny (Fast, less accurate)", "tiny"),
                        ("🐕 Base (Balanced)", "base"),
                        ("🦊 Small (Good trade-off)", "small"),
                        ("🐺 Medium (Precise)", "medium"),
                        ("🦁 Large-v3 (Very precise)", "large-v3"),
                        ("🚀 Large-v3-turbo (Fast & Precise)", "large-v3-turbo"),
                    ],
                    value="base",
                    label="Whisper Model",
                    info="Larger models are more accurate but slower.",
                )

                language_dropdown = gr.Dropdown(
                    choices=[
                        ("🌐 Auto Detection", "auto"),
                        ("🇬🇧 English", "en"),
                        ("🇫🇷 French", "fr"),
                        ("🇪🇸 Spanish", "es"),
                        ("🇩🇪 German", "de"),
                        ("🇮🇹 Italian", "it"),
                        ("🇵🇹 Portuguese", "pt"),
                        ("🇳🇱 Dutch", "nl"),
                        ("🇷🇺 Russian", "ru"),
                        ("🇨🇳 Chinese", "zh"),
                        ("🇯🇵 Japanese", "ja"),
                        ("🇰🇷 Korean", "ko"),
                        ("🇸🇦 Arabic", "ar"),
                    ],
                    value="auto",
                    label="Audio Language",
                )

                task_radio = gr.Radio(
                    choices=[
                        ("📝 Transcribe", "transcribe"),
                        ("🌍 Translate to English", "translate"),
                    ],
                    value="transcribe",
                    label="Task",
                )

                timestamps_checkbox = gr.Checkbox(
                    label="📍 Show Timestamps", value=False
                )

                with gr.Accordion("⚡ Advanced Options", open=False):
                    device_radio = gr.Radio(
                        choices=["cpu", "cuda"],
                        value="cpu",
                        label="Device",
                        info="Use 'cuda' if you have a compatible NVIDIA GPU.",
                    )

                    compute_dropdown = gr.Dropdown(
                        choices=["int8", "float16", "float32"],
                        value="int8",
                        label="Compute Type",
                        info="int8 = faster, float32 = more precise",
                    )

                transcribe_btn = gr.Button(
                    "🦅 Transcribe", variant="primary", size="lg"
                )

            with gr.Column(scale=1):
                gr.Markdown("### 📄 Result")

                status_text = gr.Textbox(label="Status", interactive=False, max_lines=1)

                transcription_output = gr.Textbox(
                    label="Transcription (Select and Copy with Ctrl+C)",
                    lines=15,
                    max_lines=30,
                )

                info_output = gr.Markdown(label="Information")

                gr.Markdown("### 💾 Export")

                with gr.Row():
                    export_srt_btn = gr.Button("📝 Export SRT", size="sm")
                    export_vtt_btn = gr.Button("🌐 Export VTT", size="sm")
                    export_txt_btn = gr.Button("📄 Export TXT", size="sm")
                    export_json_btn = gr.Button("📊 Export JSON", size="sm")
                    export_csv_btn = gr.Button("📈 Export CSV", size="sm")

                export_output = gr.Textbox(
                    label="Export Result",
                    lines=10,
                    max_lines=20,
                    interactive=True,
                )

        # Events
        transcribe_btn.click(
            fn=transcribe_wrapper,
            inputs=[
                audio_input,
                model_dropdown,
                language_dropdown,
                task_radio,
                timestamps_checkbox,
                device_radio,
                compute_dropdown,
            ],
            outputs=[transcription_output, info_output, status_text],
        )

        # Export events
        export_srt_btn.click(
            fn=lambda: export_wrapper("srt"),
            outputs=[export_output],
        )
        export_vtt_btn.click(
            fn=lambda: export_wrapper("vtt"),
            outputs=[export_output],
        )
        export_txt_btn.click(
            fn=lambda: export_wrapper("txt", include_timestamps=False),
            outputs=[export_output],
        )
        export_json_btn.click(
            fn=lambda: export_wrapper("json"),
            outputs=[export_output],
        )
        export_csv_btn.click(
            fn=lambda: export_wrapper("csv"),
            outputs=[export_output],
        )

        # Footer
        gr.Markdown("""
        ---
        ### 💡 Tips
        
        | Model | Speed | Precision | RAM | Recommended Usage |
        |-------|-------|-----------|-----|-------------------|
        | tiny | ⚡⚡⚡⚡⚡ | ⭐⭐ | ~1 GB | Quick tests |
        | base | ⚡⚡⚡⚡ | ⭐⭐⭐ | ~1 GB | Daily usage |
        | small | ⚡⚡⚡ | ⭐⭐⭐⭐ | ~2 GB | Good balance |
        | medium | ⚡⚡ | ⭐⭐⭐⭐ | ~5 GB | Important content |
        | large-v3 | ⚡ | ⭐⭐⭐⭐⭐ | ~10 GB | Max precision |
        | large-v3-turbo | ⚡⚡⚡ | ⭐⭐⭐⭐⭐ | ~6 GB | **Recommended** |
        
        ---
        🔒 **Privacy**: Everything runs locally. No data leaves your machine.
        """)

    return app  # type: ignore[no-any-return]
