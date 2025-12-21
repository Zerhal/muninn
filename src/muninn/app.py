"""
Entry point for Muninn.
"""

import argparse
import threading

from .core import MuninnEngine
from .ui import create_interface


def _launch_api(host: str, port: int):
    """Launch FastAPI server in a separate thread."""
    import uvicorn

    from .api import app as api_app

    uvicorn.run(
        api_app,
        host=host,
        port=port,
        log_level="info",
    )


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Muninn - Local Audio Transcription Service",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Launch UI only (default)
  muninn --ui

  # Launch API only
  muninn --api

  # Launch both UI and API
  muninn --ui --api

  # Custom ports
  muninn --api --api-port 8000 --ui --ui-port 7860
        """,
    )

    parser.add_argument(
        "--ui",
        action="store_true",
        help="Launch Gradio UI (default: True if no --api flag)",
    )
    parser.add_argument(
        "--api",
        action="store_true",
        help="Launch FastAPI server",
    )
    parser.add_argument(
        "--ui-port",
        type=int,
        default=7860,
        help="Port for Gradio UI (default: 7860)",
    )
    parser.add_argument(
        "--api-port",
        type=int,
        default=8000,
        help="Port for FastAPI (default: 8000)",
    )
    parser.add_argument(
        "--api-host",
        type=str,
        default="0.0.0.0",
        help="Host for FastAPI (default: 0.0.0.0)",
    )
    parser.add_argument(
        "--ui-host",
        type=str,
        default="0.0.0.0",
        help="Host for Gradio UI (default: 0.0.0.0)",
    )

    args = parser.parse_args()

    # If neither --ui nor --api is specified, default to UI only
    if not args.ui and not args.api:
        args.ui = True

    # Launch API only (blocks until interrupted)
    if args.api and not args.ui:
        print(f"🦅 Starting Muninn API on {args.api_host}:{args.api_port}...")
        print(f"📚 API Documentation: http://{args.api_host}:{args.api_port}/docs")
        print(f"📖 ReDoc: http://{args.api_host}:{args.api_port}/redoc")
        _launch_api(args.api_host, args.api_port)

    # Launch both API and UI
    elif args.api and args.ui:
        print(f"🦅 Starting Muninn API on {args.api_host}:{args.api_port}...")
        print(f"📚 API Documentation: http://{args.api_host}:{args.api_port}/docs")
        print(f"📖 ReDoc: http://{args.api_host}:{args.api_port}/redoc")

        api_thread = threading.Thread(
            target=_launch_api,
            args=(args.api_host, args.api_port),
            daemon=True,
        )
        api_thread.start()

        print("🦅 Starting Muninn UI...")
        engine = MuninnEngine()
        app = create_interface(engine)
        app.launch(
            server_name=args.ui_host,
            server_port=args.ui_port,
            share=False,
            show_error=True,
        )

    # Launch UI only (blocks until closed)
    elif args.ui:
        print("🦅 Starting Muninn UI...")
        engine = MuninnEngine()
        app = create_interface(engine)
        app.launch(
            server_name=args.ui_host,
            server_port=args.ui_port,
            share=False,
            show_error=True,
        )


if __name__ == "__main__":
    main()
