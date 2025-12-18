# Contributing to Muninn

Thank you for your interest in contributing to Muninn! 🦅

## getting Started

1.  **Fork the repository** on GitHub.
2.  **Clone your fork** locally:
    ```bash
    git clone https://github.com/Zerhal/muninn.git
    cd muninn
    ```
3.  **Install dependencies** using `uv` (recommended) or pip:
    ```bash
    # Install uv if you haven't already
    curl -LsSf https://astral.sh/uv/install.sh | sh
    
    # Create virtualenv and install dependencies
    uv venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    uv pip install -e ".[dev]"
    ```

## Development Workflow

1.  **Create a branch** for your feature or fix:
    ```bash
    git checkout -b feature/amazing-feature
    ```
2.  **Make your changes**.
3.  **Run checks**:
    ```bash
    # Run linting
    uv run ruff check .
    `
    # Run tests
    uv run pytest
    ```
4.  **Commit your changes** following [Conventional Commits](https://www.conventionalcommits.org/).

## Coding Standards

-   **Language**: Python 3.10+.
-   **Style**: We use `ruff` for linting and formatting.
-   **Typing**: Static type hints are required for all new code.
-   **English**: All code, comments, and documentation must be in English.

## Pull Requests

1.  Push your branch to GitHub.
2.  Open a Pull Request against the `main` branch.
3.  Describe your changes clearly.
4.  Wait for CI checks to pass.

Happy Coding!
