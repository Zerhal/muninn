# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.0](https://github.com/Zerhal/muninn/compare/muninn-v1.1.1...muninn-v1.2.0) (2025-12-21)


### ✨ Features

* **api:** integrate FastAPI for audio transcription service ([#14](https://github.com/Zerhal/muninn/issues/14)) ([d3d47ee](https://github.com/Zerhal/muninn/commit/d3d47ee6dd71b546cac9b1341b44103527746fee))

## [1.1.1](https://github.com/Zerhal/muninn/compare/muninn-v1.1.0...muninn-v1.1.1) (2025-12-21)


### 🧹 Chores

* Bump version to 1.2.0 and update README with new features ([#12](https://github.com/Zerhal/muninn/issues/12)) ([0070bde](https://github.com/Zerhal/muninn/commit/0070bde8f626dcdeff89b8e957732af67488b93f))

## [1.1.0](https://github.com/Zerhal/muninn/compare/muninn-v1.0.0...muninn-v1.1.0) (2025-12-20)


### ✨ Features

* Initial project setup with application code, dependencies, configuration ([db69b02](https://github.com/Zerhal/muninn/commit/db69b028c94a935b21dae0c567087c470c1362fc))


### 👷 CI/CD

* **deps:** Bump actions/checkout from 4 to 6 ([#5](https://github.com/Zerhal/muninn/issues/5)) ([2aff089](https://github.com/Zerhal/muninn/commit/2aff0896d0cc3dc1588139d1213b57f911a6a89e))
* **deps:** Bump astral-sh/setup-uv from 4 to 7 ([#3](https://github.com/Zerhal/muninn/issues/3)) ([447042a](https://github.com/Zerhal/muninn/commit/447042a6f9cc3213b6ec950a9c9a000052f0af63))
* **deps:** Bump codecov/codecov-action from 4 to 5 ([#4](https://github.com/Zerhal/muninn/issues/4)) ([ad483b1](https://github.com/Zerhal/muninn/commit/ad483b158cf6663bc67b01c0050e0b64963926c9))
* **deps:** Bump google-github-actions/release-please-action from 3 to 4 ([#2](https://github.com/Zerhal/muninn/issues/2)) ([74ee1b6](https://github.com/Zerhal/muninn/commit/74ee1b6b31cb6b2c9c694f5a40be9a6e3ebc2431))


### 🧹 Chores

* **deps:** Bump python from 3.10-slim to 3.14-slim ([#6](https://github.com/Zerhal/muninn/issues/6)) ([0f9fbad](https://github.com/Zerhal/muninn/commit/0f9fbad1b4b72d4ad76c4ff7585cf199224165cc))
* Update project structure ([#1](https://github.com/Zerhal/muninn/issues/1)) ([739b05e](https://github.com/Zerhal/muninn/commit/739b05e66616eb7bbfad7cabe18603b740298ecd))
* Update project structure with initial files including .gitignore, changelog, code of conduct, contributors, security policy, and GitHub workflows ([#10](https://github.com/Zerhal/muninn/issues/10)) ([017b7b8](https://github.com/Zerhal/muninn/commit/017b7b8cfd75b526e2eef8f84dbaf57ae5122c61))
* Update project structure with initial files including .gitignore, changelog, code of conduct, contributors, security policy, and GitHub workflows ([#7](https://github.com/Zerhal/muninn/issues/7)) ([0888596](https://github.com/Zerhal/muninn/commit/088859639cf5ec32be52c7cf5066b3281ac38832))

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
