"""Cloud and academic UI tests using isolated sessions and no physical camera."""

from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock

import numpy as np
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from model.cloud_demo import DemoEngine, prediction
from src.ui import demo_app
from src.ui.content import PAGES


def test_demo_pages_and_snapshot_toggle():
    app = AppTest.from_file(Path("demo.py").resolve(), default_timeout=30).run()
    assert not app.exception
    for page in PAGES:
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception, page
        if page == "Live Recognition":
            assert app.get("component_instance")
            app.main.radio[0].set_value("Snapshot").run()
            assert not app.exception and app.get("camera_input")
            assert not app.get("component_instance")


def test_academic_retry_and_navigation(monkeypatch):
    state = NS(playing=False, signalling=False)
    mock = Mock(return_value=NS(state=state))
    monkeypatch.setattr("streamlit_webrtc.webrtc_streamer", mock)
    model = object()
    monkeypatch.setattr(
        "model.inference.accepted_artifact", Mock(side_effect=[FileNotFoundError(), model])
    )
    st.cache_resource.clear()
    try:
        app = AppTest.from_file(Path("app.py").resolve(), default_timeout=30).run()
        app.sidebar.radio[0].set_value("Live Recognition").run()
        assert not app.exception and mock.call_args.kwargs["desired_playing_state"] is False
        slot = app.session_state["gesture_live"]
        slot.create()
        next(b for b in app.button if b.label == "Retry trusted model").click().run()
        assert not app.exception and slot.snapshot()["ended"]
        current = app.session_state["gesture_live"]
        assert current is not slot and current.artifact is model
        current.create()
        app.sidebar.radio[0].set_value("Overview").run()
        assert not app.exception and current.snapshot()["ended"]
    finally:
        st.cache_resource.clear()


@pytest.mark.parametrize("source", ["Image", "Snapshot"])
def test_server_sources_use_same_decoder(source, monkeypatch):
    process = Mock(return_value=({"state": "no_hand", "message": "No hand"}, None))
    monkeypatch.setattr(demo_app, "process_still", process)
    monkeypatch.setattr(demo_app, "show_result", Mock())
    demo_app.show_still(NS(getvalue=lambda: b"image bytes"), source)
    process.assert_called_once_with(b"image bytes")


def test_real_server_still():
    path = Path("data/samples/thumb_up.jpg")
    if not path.exists() or not any(
        p.exists()
        for p in (
            Path("assets/gesture_recognizer.task"),
            Path("src/ui/browser_gesture/gesture_recognizer.task"),
        )
    ):
        pytest.skip("Stage licensed demo and smoke assets for local integration")
    result, output = demo_app.process_still(path.read_bytes())
    assert result["state"] == "recognized" and result["label"] == "Thumb_Up"
    assert output is not None
    with DemoEngine() as engine:
        assert engine.process(np.zeros((128, 128, 3), np.uint8))[0]["state"] == "no_hand"
    assert not engine.available


def test_demo_bad_input_init_and_score(monkeypatch):
    with pytest.raises(ValueError):
        demo_app.process_still(b"bad image")
    monkeypatch.setattr("model.cloud_demo.asset", Mock(side_effect=OSError()))
    with DemoEngine() as engine:
        assert not engine.available
    detected = NS(hand_landmarks=[[]], gestures=[[NS(category_name="Victory", score=float("inf"))]])
    assert prediction(detected)["state"] == "unknown"
