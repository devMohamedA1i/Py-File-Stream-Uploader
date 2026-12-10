"""Chunked upload validation helpers."""

from __future__ import annotations

MAGIC = {
    "image/png": [b"\x89PNG\r\n\x1a\n"],
    "image/jpeg": [b"\xff\xd8\xff"],
    "application/pdf": [b"%PDF-"],
    "application/zip": [b"PK\x03\x04"],
    "application/gzip": [b"\x1f\x8b"],
    "text/plain": [],
}


def detect_mime(data):
    for mime, signatures in MAGIC.items():
        if signatures and any(data.startswith(sig) for sig in signatures):
            return mime
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if all(ch.isprintable() or ch in "\r\n\t" for ch in text[:1024]):
        return "text/plain"
    return None


def mime_matches(declared, detected):
    if declared is None:
        return detected is not None
    if detected is None:
        return False
    if declared == "image/jpg":
        declared = "image/jpeg"
    return declared == detected
