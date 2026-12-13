"""Run a real local Streamlit session without a browser, camera or mocked runtime."""

import json
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from streamlit.proto.BackMsg_pb2 import BackMsg
from streamlit.proto.ForwardMsg_pb2 import ForwardMsg
from websockets.sync.client import connect

ROOT = Path(__file__).resolve().parents[1]


def check(page="Live Recognition") -> dict:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(ROOT / "app.py"),
        "--server.address",
        "127.0.0.1",
        "--server.port",
        str(port),
        "--server.headless",
        "true",
        "--browser.gatherUsageStats",
        "false",
    ]
    with tempfile.TemporaryFile() as log:
        process = subprocess.Popen(command, cwd=ROOT, stdout=log, stderr=log)
        try:
            deadline = time.monotonic() + 40
            while True:
                try:
                    with urllib.request.urlopen(url + "/_stcore/health", timeout=2) as response:
                        assert response.status == 200
                        break
                except (urllib.error.URLError, TimeoutError):
                    if process.poll() is not None or time.monotonic() >= deadline:
                        log.seek(0)
                        raise RuntimeError(log.read().decode(errors="replace")) from None
                    time.sleep(0.2)
            with urllib.request.urlopen(url, timeout=5) as response:
                assert response.status == 200
            alerts, components = [], []
            with connect(
                f"ws://127.0.0.1:{port}/_stcore/stream",
                origin=url,
                subprotocols=["streamlit"],
                open_timeout=10,
            ) as websocket:
                request = BackMsg()
                request.rerun_script.query_string = "page=" + page.replace(" ", "+")
                request.rerun_script.context_info.url = url
                websocket.send(request.SerializeToString())
                for _ in range(200):
                    message = ForwardMsg.FromString(websocket.recv(timeout=40))
                    if message.HasField("delta") and message.delta.HasField("new_element"):
                        element = message.delta.new_element
                        kind = element.WhichOneof("type")
                        if kind == "exception":
                            raise RuntimeError(element.exception.message)
                        if kind == "alert":
                            alerts.append(element.alert.body)
                        if kind == "component_instance":
                            components.append(element.component_instance.component_name)
                    if message.WhichOneof("type") == "script_finished":
                        assert message.script_finished == ForwardMsg.FINISHED_SUCCESSFULLY
                        break
                else:
                    raise RuntimeError("Streamlit did not finish its script")
            return {
                "http_status": 200,
                "health_status": 200,
                "script_finished": True,
                "model_unavailable_warning": any("Trusted model unavailable" in s for s in alerts),
                "model_available": any("Trusted model ready" in s for s in alerts),
                "camera_error": any("Camera preview unavailable" in s for s in alerts),
                "component_names": components,
                "physical_camera_frames": "UNVERIFIED",
            }
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


if __name__ == "__main__":
    result = check()
    Path("reports/evidence/m1-streamlit.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, indent=2))
