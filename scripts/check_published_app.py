"""Real script sessions against the running localhost-scoped app service."""

import json
import urllib.request
from pathlib import Path

from streamlit.proto.BackMsg_pb2 import BackMsg
from streamlit.proto.ForwardMsg_pb2 import ForwardMsg
from websockets.sync.client import connect


def check(url="http://127.0.0.1:8501"):
    for endpoint in ("/", "/_stcore/health"):
        with urllib.request.urlopen(url + endpoint, timeout=10) as response:
            assert response.status == 200
    pages = {}
    for page in ("Overview", "Live Recognition", "Image Recognition", "Model Performance"):
        alerts, components = [], []
        with connect(
            url.replace("http://", "ws://") + "/_stcore/stream",
            origin=url,
            subprotocols=["streamlit"],
            open_timeout=10,
        ) as websocket:
            request = BackMsg()
            request.rerun_script.query_string = "page=" + page.replace(" ", "+")
            request.rerun_script.context_info.url = url
            websocket.send(request.SerializeToString())
            for _ in range(400):
                message = ForwardMsg.FromString(websocket.recv(timeout=40))
                if message.HasField("delta") and message.delta.HasField("new_element"):
                    element = message.delta.new_element
                    if element.WhichOneof("type") == "exception":
                        raise RuntimeError(element.exception.message)
                    if element.WhichOneof("type") == "alert":
                        alerts.append(element.alert.body)
                    if element.WhichOneof("type") == "component_instance":
                        components.append(element.component_instance.component_name)
                if message.WhichOneof("type") == "script_finished":
                    assert message.script_finished == ForwardMsg.FINISHED_SUCCESSFULLY
                    break
            else:
                raise RuntimeError("Script did not complete")
        assert any("Trusted model ready" in alert for alert in alerts)
        if page == "Live Recognition":
            assert components
        pages[page] = {"script_finished": True, "model_available": True, "components": components}
    result = {
        "status": "PASS",
        "http": 200,
        "health": 200,
        "pages": pages,
        "physical_camera": "NOT VERIFIED",
        "browser_rendering": "not verified by protocol",
    }
    Path("reports/evidence/docker/m7-published-app.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    check()
