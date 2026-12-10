"""CLI for py-file-stream-uploader."""

from __future__ import annotations

import argparse

import uvicorn

from . import __version__
from .app import create_app


def build_parser():
    p = argparse.ArgumentParser(
        prog="py-file-stream-uploader",
        description="Run a chunked upload API with SHA-256 and MIME validation.",
    )
    p.add_argument("--upload-dir", default="uploads")
    p.add_argument("--max-bytes", type=int, default=10_000_000)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    uvicorn.run(create_app(args.upload_dir, args.max_bytes), host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
