# 🦅 Muninn

> _"Muninn listens, remembers, and reports."_

**Muninn** is a local, privacy-focused audio transcription tool powered by [Faster-Whisper](https://github.com/SYSTRAN/faster-whisper). It provides a clean, modern web interface to transcribe audio files using state-of-the-art AI models directly on your machine.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Privacy](https://img.shields.io/badge/privacy-100%25%20local-green)
![Version](https://img.shields.io/badge/version-1.2.0-blue.svg)
![CI](https://img.shields.io/github/actions/workflow/status/Zerhal/muninn/ci.yml?label=CI)
![GitHub Issues](https://img.shields.io/github/issues/Zerhal/muninn)
![GitHub Pull Requests](https://img.shields.io/github/issues-pr/Zerhal/muninn)
![GitHub Stars](https://img.shields.io/github/stars/Zerhal/muninn?style=social)
![GitHub Forks](https://img.shields.io/github/forks/Zerhal/muninn?style=social)

## ✨ Features

- **100% Local**: No API keys, no data upload. Your audio never leaves your device.
- **High Performance**: Uses `faster-whisper` (CTranslate2) for up to 4x speedup over OpenAI's implementation. Optimized for speed with configurable parameters.
- **GPU Support**: Optional NVIDIA CUDA acceleration.
- **Multi-language**: Supports 99+ languages with auto-detection.
- **Modern UI**: Built with Gradio 6.0+ with tabbed interface for better organization.
- **Export Formats**: Export transcriptions in multiple formats:
  - **SRT** (SubRip) - Standard subtitle format
  - **VTT** (WebVTT) - Web subtitle format
  - **TXT** - Plain text with optional timestamps
  - **JSON** - Structured format with metadata
  - **CSV** - Tabular format for analysis
- **Fast Transcription**: Optimized pipeline with ~5x faster processing using optimized beam search and processing.

## 🚀 Installation & Usage

We use [uv](https://github.com/astral-sh/uv) for lightning-fast dependency management.

### Prerequisites

- [uv](https://github.com/astral-sh/uv) installed (`curl -LsSf https://astral.sh/uv/install.sh | sh` or `pip install uv`)
- [FFmpeg](https://ffmpeg.org/) installed and available in your PATH.
- (Optional) NVIDIA Driver & CUDA Toolkit for GPU acceleration.

### Quick Start with uv

1.  **Clone the repository**:

    ```bash
    git clone https://github.com/Zerhal/muninn.git
    cd muninn
    ```

2.  **Install dependencies**:

    ```bash
    uv sync
    ```

3.  **Run Muninn**:
    ```bash
    uv run muninn
    ```
    Open your browser at `http://localhost:7860`.

### Usage

1. **Transcribe Audio**: Upload an audio file or record from microphone, select your preferred model and settings, then click "Transcribe".

2. **Export Results**: After transcription, switch to the "Export" tab to download your transcription in various formats:
   - **SRT/VTT**: For video subtitles
   - **TXT**: For plain text editing
   - **JSON**: For programmatic access
   - **CSV**: For data analysis

### Adding Dependencies

To add a new package (e.g., pandas):

```bash
uv add pandas
```

## 🛠️ Development

```bash
# Install all dependencies (including dev)
uv sync --all-extras --dev

# Run linter
uv run ruff check .

# Run tests
uv run pytest
```

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

See [CONTRIBUTORS.md](CONTRIBUTORS.md) for a list of contributors.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
