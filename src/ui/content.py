"""Presentation names and aggregate benchmark data, never model rows."""

import json
from pathlib import Path

GESTURES = {
    "like": ("👍", "Thumbs Up", "Raise your thumb with the other fingers curled."),
    "dislike": ("👎", "Thumbs Down", "Point your thumb downward with fingers curled."),
    "fist": ("✊", "Fist", "Close all fingers into a fist."),
    "palm": ("✋", "Palm", "Open your palm with all five fingers extended."),
    "peace": ("✌️", "Peace / Victory", "Extend your index and middle fingers in a V."),
    "ok": ("👌", "OK", "Touch your thumb and index finger; extend the other fingers."),
    "one": ("☝️", "One", "Raise your index finger with the remaining fingers curled."),
    "call": ("🤙", "Call", "Extend your thumb and little finger."),
    "rock": ("🤘", "Rock", "Extend your index and little finger; curl the middle fingers."),
}
PAGES = (
    "Overview",
    "Live Recognition",
    "Image Recognition",
    "Gesture Library",
    "Model Performance",
    "How It Works",
    "About",
)


def benchmark():
    try:
        test = json.loads(Path("reports/metrics/m5-test-evaluation.json").read_text())
        data = json.loads(Path("reports/metrics/m2-validation.json").read_text())
        return test, data
    except (OSError, ValueError):
        return None, None
