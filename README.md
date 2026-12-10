# py-file-stream-uploader

Chunked streaming upload endpoint with SHA-256 checks, magic-byte MIME validation, and size caps.

Built in Python for FastAPI and modern backend engineering—production-ready, async-friendly, and tested offline without external services.

## Problem

Large uploads should not be buffered entirely in memory before validation. This service streams chunks to disk, tracks progress, and verifies integrity and content type before marking an upload complete.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Run the service:

```bash
py-file-stream-uploader --upload-dir uploads --max-bytes 10000000 --port 8080
```

3. Create, append, and complete an upload with curl:

```bash
curl -s localhost:8080/uploads -H 'Content-Type: application/json' -d '{"filename":"x.png","size":8,"sha256":"<hex>","mime_type":"image/png"}'
curl -s localhost:8080/uploads/<upload_id>/chunks -X PUT --data-binary @x.png
curl -s localhost:8080/uploads/<upload_id>/complete -X POST
```

## Architecture

`POST /uploads` creates a session and file. `PUT /uploads/{id}/chunks` streams each request body to disk. `POST /uploads/{id}/complete` verifies byte count, full SHA-256, and magic-byte MIME type before completion.

## Usage

```python
from py_file_stream_uploader import create_app

app = create_app(upload_dir="uploads", max_bytes=10_000_000)
```

CLI flags: `--upload-dir`, `--max-bytes`, `--host`, and `--port`.

## License

Apache-2.0. See [LICENSE](LICENSE).
