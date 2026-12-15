import io
import json
from pathlib import Path

import pytest

from src.cloud import detector_asset, ice_configuration


def test_local_resources_do_not_download(monkeypatch, tmp_path):
    monkeypatch.delenv("GESTUREAI_CLOUD", raising=False)
    path = tmp_path / "absent.task"
    assert detector_asset(path) == path
    assert ice_configuration() == {"iceServers": []}


def test_cloud_checksum_failure(monkeypatch, tmp_path):
    monkeypatch.setenv("GESTUREAI_CLOUD", "1")
    path = tmp_path / "detector.task"
    with pytest.raises(ValueError, match="checksum"):
        detector_asset(path, lambda *a, **k: io.BytesIO(b"wrong"))
    assert not path.exists()


def test_cloud_cache_and_stun(monkeypatch, tmp_path):
    import hashlib

    monkeypatch.setenv("GESTUREAI_CLOUD", "1")
    payload = b"verified detector fixture"
    entry = {
        "size_bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "url": "https://example.invalid/asset",
    }
    original = Path.read_text
    monkeypatch.setattr(
        Path,
        "read_text",
        lambda p, *a, **k: (
            json.dumps([entry]) if p.name == "m1-assets.json" else original(p, *a, **k)
        ),
    )
    path = tmp_path / "cache" / "detector.task"
    assert detector_asset(path, lambda *a, **k: io.BytesIO(payload)).read_bytes() == payload
    assert detector_asset(path).read_bytes() == payload
    assert ice_configuration()["iceServers"][0]["urls"][0].startswith("stun:")
    with pytest.raises(ValueError):
        ice_configuration({"turn": {"expires_at": 0}})


def test_cloud_missing_optional_secrets(monkeypatch):
    class MissingSecrets:
        def get(self, *args):
            raise FileNotFoundError("No secrets configured")

    monkeypatch.setenv("GESTUREAI_CLOUD", "1")
    assert len(ice_configuration(MissingSecrets())["iceServers"]) == 1
