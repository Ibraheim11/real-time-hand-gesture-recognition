"""Browser-only MediaPipe component. No camera pixels cross the Python boundary."""

from pathlib import Path

import streamlit.components.v1 as components

_component = components.declare_component(
    "gestureai_browser_live", path=str(Path(__file__).parent / "browser_gesture")
)


def browser_live():
    return _component(key="gestureai-browser-live", default=None)
