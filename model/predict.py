"""Functional M6 interface using the frozen trusted artifact and shared preprocessing."""

from model.inference import accepted_artifact, state_result


def predict_gesture(landmarks, *, artifact=None):
    """One hand's 21x2 points or None for no hand; no arbitrary model paths."""
    try:
        runtime = artifact if artifact is not None else accepted_artifact()
    except (OSError, ValueError, KeyError, RuntimeError):
        return state_result("model_unavailable")
    return runtime.predict_hands([] if landmarks is None else [landmarks])
