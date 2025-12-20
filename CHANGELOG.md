# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-XX-XX

### Added
- Initial release
- Audio transcription with Faster-Whisper
- Gradio web interface
- Support for multiple Whisper models (base, small, medium, large-v3-turbo)
- GPU acceleration support (CUDA)
- Multi-language support with auto-detection
- Timestamp support in transcriptions
- Real-time factor (RTF) statistics
- Local, privacy-focused architecture (100% local processing)

### Technical Details
- Built with Python 3.10+
- Uses `uv` for fast dependency management
- Supports CPU and GPU (CUDA) inference
- Multiple compute types (int8, float16, float32)

