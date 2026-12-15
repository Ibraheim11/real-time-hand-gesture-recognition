"""Server-only Cloudflare TURN issuance with bounded process-wide caching."""

import copy
import hashlib
import json
import re
import time
import urllib.request
from threading import Lock

from src.cloud import cloud_enabled

_LOCK = Lock()
_CACHE = {}
STUN = {"iceServers": [{"urls": ["stun:stun.cloudflare.com:3478", "stun:stun.cloudflare.com:443"]}]}


def configuration(secrets, opener=None, clock=time.monotonic):
    if not cloud_enabled():
        return {"iceServers": []}, "Local ICE configuration"
    try:
        key = secrets.get("CLOUDFLARE_TURN_KEY_ID", "")
        token = secrets.get("CLOUDFLARE_TURN_KEY_API_TOKEN", "")
    except FileNotFoundError:
        key, token = "", ""
    if not key or not token:
        return copy.deepcopy(
            STUN
        ), "TURN not configured; STUN only. Use camera snapshot if streaming fails."
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", key):
        return copy.deepcopy(STUN), "Invalid TURN key configuration; use camera snapshot."
    fingerprint = hashlib.sha256(f"{key}:{token}".encode()).hexdigest()
    with _LOCK:
        now = clock()
        if _CACHE.get("key") == fingerprint and now < _CACHE["until"]:
            return copy.deepcopy(_CACHE["config"]), _CACHE["status"]
        try:
            request = urllib.request.Request(
                f"https://rtc.live.cloudflare.com/v1/turn/keys/{key}/credentials/generate-ice-servers",
                data=json.dumps({"ttl": 3600}).encode(),
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                method="POST",
            )
            with (opener or urllib.request.urlopen)(request, timeout=10) as response:
                data = response.read(65537)
            if len(data) > 65536:
                raise ValueError("Oversized response")
            servers = json.loads(data)["iceServers"]
            clean = []
            has_turn = False
            if not isinstance(servers, list) or not 1 <= len(servers) <= 8:
                raise ValueError("Invalid ICE response")
            for entry in servers:
                urls = entry["urls"]
                urls = [urls] if isinstance(urls, str) else urls
                if (
                    not isinstance(urls, list)
                    or not urls
                    or any(
                        not isinstance(url, str)
                        or not url.startswith(
                            (
                                "stun:stun.cloudflare.com:",
                                "turn:turn.cloudflare.com:",
                                "turns:turn.cloudflare.com:",
                            )
                        )
                        for url in urls
                    )
                ):
                    raise ValueError("Unexpected ICE URLs")
                server = {"urls": urls}
                if any(url.startswith(("turn:", "turns:")) for url in urls):
                    username, credential = entry["username"], entry["credential"]
                    if not username or not credential or credential == token:
                        raise ValueError("Invalid temporary credential")
                    server.update(username=username, credential=credential)
                    has_turn = True
                clean.append(server)
            if not has_turn:
                raise ValueError("Missing relay")
            config, status, duration = (
                {"iceServers": clean},
                "Cloudflare temporary TURN ready (TTL 3600s)",
                3300,
            )
        except (OSError, ValueError, KeyError, TypeError):
            config, status, duration = (
                copy.deepcopy(STUN),
                "TURN issuance failed; using STUN. Retry after one minute or use camera snapshot.",
                60,
            )
        _CACHE.clear()
        _CACHE.update(key=fingerprint, until=now + duration, config=config, status=status)
        return copy.deepcopy(config), status
