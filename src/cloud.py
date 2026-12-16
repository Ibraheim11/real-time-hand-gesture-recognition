"""Opt-in cloud resources; local inference never downloads assets."""

import hashlib
import json
import os
import tempfile
import urllib.request
from pathlib import Path


def cloud_enabled():
    return os.environ.get("GESTUREAI_CLOUD") == "1"


def detector_asset(destination=Path("assets/hand_landmarker.task"), opener=None):
    if not cloud_enabled() and not destination.exists():
        return destination
    entry = json.loads(Path("reports/evidence/m1-assets.json").read_text())[0]
    expected_size, expected_hash = entry["size_bytes"], entry["sha256"]

    def valid(payload):
        return (
            len(payload) == expected_size and hashlib.sha256(payload).hexdigest() == expected_hash
        )

    if destination.is_file():
        if destination.stat().st_size != expected_size or not valid(destination.read_bytes()):
            raise ValueError("Detector cache checksum mismatch")
        return destination
    if not cloud_enabled():
        raise FileNotFoundError(destination)
    request = urllib.request.Request(entry["url"], headers={"User-Agent": "GestureAI"})
    with (opener or urllib.request.urlopen)(request, timeout=30) as response:
        payload = response.read(expected_size + 1)
    if not valid(payload):
        raise ValueError("Detector download checksum mismatch")
    destination.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as temporary:
            name = temporary.name
            temporary.write(payload)
        os.replace(name, destination)
    finally:
        if name and Path(name).exists():
            Path(name).unlink()
    return destination


def ice_configuration(settings=None):
    if not cloud_enabled():
        return {"iceServers": []}
    servers = [{"urls": ["stun:stun.l.google.com:19302"]}]
    # Only short-lived TURN credentials may be sent to the browser.
    try:
        turn = settings.get("turn", {}) if settings is not None else {}
    except FileNotFoundError:
        turn = {}
    if turn:
        import time

        if not time.time() < float(turn["expires_at"]) <= time.time() + 3600:
            raise ValueError("TURN credentials must expire within one hour")
        urls = turn["urls"]
        if (
            not isinstance(urls, list)
            or not urls
            or any(not url.startswith(("turn:", "turns:")) for url in urls)
        ):
            raise ValueError("Invalid TURN URLs")
        servers.append(
            {"urls": urls, "username": turn["username"], "credential": turn["credential"]}
        )
    return {"iceServers": servers}
