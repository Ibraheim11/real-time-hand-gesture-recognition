"""No trained gesture model exists during M1."""


def predict_gesture(landmarks: object) -> None:
    """Fail explicitly instead of fabricating a label or confidence."""
    raise NotImplementedError("Final gesture model is not available; prediction is disabled.")
