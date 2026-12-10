import hashlib

from fastapi.testclient import TestClient

from py_file_stream_uploader import create_app, detect_mime, mime_matches
from py_file_stream_uploader.cli import build_parser

PNG = b"\x89PNG\r\n\x1a\n" + b"payload"


def make_client(tmp_path):
    return TestClient(create_app(tmp_path / "uploads", max_bytes=1000))


def start(client, data=PNG, mime="image/png"):
    payload = {
        "filename": "sample.png",
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "mime_type": mime,
    }
    r = client.post("/uploads", json=payload)
    assert r.status_code == 201
    return r.json()["upload_id"]


def test_chunked_upload_roundtrip(tmp_path):
    with make_client(tmp_path) as client:
        upload_id = start(client)
        assert client.put(f"/uploads/{upload_id}/chunks", content=PNG[:4]).json()["received"] == 4
        assert client.put(f"/uploads/{upload_id}/chunks", content=PNG[4:]).json()[
            "received"
        ] == len(PNG)
        done = client.post(f"/uploads/{upload_id}/complete")
        assert done.status_code == 200
        assert done.json()["detected_mime"] == "image/png"


def test_hash_mismatch_rejected(tmp_path):
    with make_client(tmp_path) as client:
        upload_id = start(client)
        client.put(f"/uploads/{upload_id}/chunks", content=b"wrong!")
        assert client.post(f"/uploads/{upload_id}/complete").status_code == 400


def test_mime_mismatch_rejected(tmp_path):
    with make_client(tmp_path) as client:
        upload_id = start(client, mime="application/pdf")
        client.put(f"/uploads/{upload_id}/chunks", content=PNG)
        r = client.post(f"/uploads/{upload_id}/complete")
        assert r.status_code == 415


def test_size_cap_and_missing_upload(tmp_path):
    with make_client(tmp_path) as client:
        payload = {"filename": "big.bin", "size": 5000, "sha256": "0" * 64}
        assert client.post("/uploads", json=payload).status_code == 413
        assert client.get("/uploads/missing").status_code == 404


def test_detect_mime():
    assert detect_mime(b"%PDF-1.7") == "application/pdf"
    assert detect_mime(b"plain text") == "text/plain"
    assert mime_matches("image/jpg", "image/jpeg")


def test_cli_defaults():
    args = build_parser().parse_args([])
    assert args.max_bytes == 10_000_000
