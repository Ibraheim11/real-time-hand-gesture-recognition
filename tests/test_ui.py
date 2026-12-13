"""Render the actual Streamlit script with safe synthetic availability states."""

from pathlib import Path
from types import SimpleNamespace

import streamlit as st
from streamlit.testing.v1 import AppTest

from src.ui.content import PAGES


def test_render_unavailable_state(monkeypatch):
    def absent():
        raise FileNotFoundError("synthetic unavailable fixture")

    monkeypatch.setattr("model.inference.accepted_artifact", absent)
    st.cache_resource.clear()
    app = AppTest.from_file(Path("app.py").resolve(), default_timeout=30).run()
    assert not app.exception
    assert any("Trusted model unavailable" in element.value for element in app.warning)
    st.cache_resource.clear()


def test_render_available_pages_and_navigation(monkeypatch):
    monkeypatch.setattr("model.inference.accepted_artifact", lambda: SimpleNamespace())
    st.cache_resource.clear()
    app = AppTest.from_file(Path("app.py").resolve(), default_timeout=30).run()
    assert not app.exception
    assert any("Trusted model ready" in element.value for element in app.success)
    for page in PAGES:
        if page == "Live Recognition":
            continue  # Real WebSocket/component acceptance is tested separately, no mock WebRTC.
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception, page
    st.cache_resource.clear()
