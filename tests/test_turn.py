import io
import json

import pytest

from src.turn import _CACHE, configuration


@pytest.fixture(autouse=True)
def reset(monkeypatch):
    _CACHE.clear()
    monkeypatch.setenv("GESTUREAI_CLOUD", "1")


def response():
    return {
        "iceServers": [
            {"urls": ["stun:stun.cloudflare.com:3478"]},
            {
                "urls": [
                    "turn:turn.cloudflare.com:3478?transport=udp",
                    "turns:turn.cloudflare.com:443?transport=tcp",
                ],
                "username": "temporary-user",
                "credential": "temporary-password",
            },
        ]
    }


SECRETS = {"CLOUDFLARE_TURN_KEY_ID": "key123", "CLOUDFLARE_TURN_KEY_API_TOKEN": "permanent-token"}


def test_issuance_cache_expiry_and_token_separation():
    calls = []

    def opener(request, timeout):
        calls.append(request)
        assert json.loads(request.data) == {"ttl": 3600}
        assert timeout == 10
        return io.BytesIO(json.dumps(response()).encode())

    config, status = configuration(SECRETS, opener, lambda: 0)
    assert "ready" in status
    assert "permanent-token" not in json.dumps(config)
    assert "443" in json.dumps(config)
    configuration(SECRETS, opener, lambda: 3299)
    assert len(calls) == 1
    configuration(SECRETS, opener, lambda: 3300)
    assert len(calls) == 2


def test_failure_is_throttled_and_redacted():
    calls = []

    def failing(*args, **kwargs):
        calls.append(1)
        raise OSError("permanent-token")

    config, status = configuration(SECRETS, failing, lambda: 0)
    assert "failed" in status and "permanent-token" not in status
    assert all("credential" not in s for s in config["iceServers"])
    configuration(SECRETS, failing, lambda: 59)
    assert len(calls) == 1
    configuration(SECRETS, failing, lambda: 60)
    assert len(calls) == 2


def test_missing_secrets_and_local_mode(monkeypatch):
    assert "not configured" in configuration({})[1]
    monkeypatch.delenv("GESTUREAI_CLOUD")
    assert configuration(SECRETS)[0] == {"iceServers": []}


def test_invalid_api_response_fails_closed():
    config, status = configuration(
        SECRETS, lambda *a, **k: io.BytesIO(b'{"iceServers": []}'), lambda: 0
    )
    assert "failed" in status
    assert "credential" not in json.dumps(config)


def test_live_page_offers_snapshot_without_turn_credentials(monkeypatch):
    from pathlib import Path
    from types import SimpleNamespace

    from streamlit.testing.v1 import AppTest

    monkeypatch.setenv("GESTUREAI_CLOUD", "1")
    # AppTest has no real session manager for a WebRTC peer connection.
    monkeypatch.setattr(
        "streamlit_webrtc.webrtc_streamer",
        lambda **kwargs: SimpleNamespace(state=SimpleNamespace(playing=False)),
    )
    app = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "src/ui/demo_app.py", default_timeout=30
    ).run()
    app.radio[0].set_value("Live Recognition").run()
    assert not app.exception
    assert len(app.get("camera_input")) == 1
    app.radio[0].set_value("Image Recognition").run()
    assert not app.exception
    assert len(app.get("file_uploader")) == 1
