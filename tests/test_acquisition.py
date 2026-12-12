"""HTTP failure/resume contract without external network access."""

import io
import json

import pytest

from src.data.acquisition import download
from src.data.remote_zip import RangeReader


class Response(io.BytesIO):
    def __init__(self, payload, headers, status=200):
        super().__init__(payload)
        self.headers, self.status = headers, status


def test_download_resume_size_and_etag(tmp_path, monkeypatch):
    payload = b"0123456789" * 1000
    calls = []

    def open_url(request, timeout):
        calls.append(request)
        headers = {"Content-Length": str(len(payload)), "ETag": '"fixed"'}
        if request.get_method() == "HEAD":
            return Response(b"", headers)
        assert request.get_header("Range") == "bytes=100-"
        assert request.get_header("If-range") == '"fixed"'
        headers["Content-Range"] = f"bytes 100-{len(payload) - 1}/{len(payload)}"
        return Response(payload[100:], headers, 206)

    monkeypatch.setattr("urllib.request.urlopen", open_url)
    destination = tmp_path / "fixture.bin"
    destination.with_suffix(".bin.part").write_bytes(payload[:100])
    metadata = {"url": "https://example.test/fixture", "bytes": len(payload), "etag": '"fixed"'}
    destination.with_suffix(".bin.http.json").write_text(json.dumps(metadata))
    first = download(metadata["url"], destination, len(payload))
    assert destination.read_bytes() == payload
    assert download(metadata["url"], destination, len(payload)) == first
    assert len(calls) == 3  # HEAD, resumed GET, reuse HEAD.
    with pytest.raises(ValueError, match="budget"):
        download(metadata["url"], destination, 1)


def test_range_reader_rejects_full_response(monkeypatch):
    def open_url(request, timeout):
        return Response(b"source", {"Content-Length": "6", "ETag": '"fixed"'}, 200)

    monkeypatch.setattr("urllib.request.urlopen", open_url)
    source = RangeReader("https://example.test/fixture")
    with pytest.raises(ValueError, match="full archive download refused"):
        source.read(1)


def test_range_reader_caches_and_enforces_budget(monkeypatch):
    payload = b"0123456789"
    calls = []

    def open_url(request, timeout):
        calls.append(request)
        headers = {"Content-Length": "10", "ETag": '"fixed"'}
        if request.get_method() == "HEAD":
            return Response(b"", headers)
        headers["Content-Range"] = "bytes 0-9/10"
        return Response(payload, headers, 206)

    monkeypatch.setattr("urllib.request.urlopen", open_url)
    source = RangeReader("https://example.test/fixture", budget=10)
    assert source.read(2) == b"01"
    source.seek(8)
    assert source.read(2) == b"89"
    assert len(calls) == 2 and source.transferred == 10
    source = RangeReader("https://example.test/fixture", budget=1)
    with pytest.raises(ValueError, match="budget"):
        source.read(1)
