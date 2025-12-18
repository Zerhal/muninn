"""
Entry point for Muninn.
"""
from .core import MuninnEngine
from .ui import create_interface


def main():
    """Main entry point."""
    print("🦅 Starting Muninn...")
    engine = MuninnEngine()
    app = create_interface(engine)
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )

if __name__ == "__main__":
    main()
