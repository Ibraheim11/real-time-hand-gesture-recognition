"""Trusted local artifact loading and the M5 inference contract, without a UI."""

import json
from pathlib import Path

import joblib
import numpy as np
import sklearn

from model.preprocess import FEATURE_NAMES, VERSION, features
from src.data.acquisition import sha256
from src.training.data import LABELS, validate_matrix


class GestureArtifact:
    def __init__(self, model, manifest):
        self.model, self.manifest = model, manifest
        if (
            manifest.get("feature_version") != VERSION
            or manifest.get("feature_dimension") != 52
            or tuple(manifest.get("feature_names", [])) != FEATURE_NAMES
        ):
            raise ValueError("Incompatible feature schema")
        if manifest.get("sklearn_version") != sklearn.__version__:
            raise ValueError("Incompatible sklearn version")
        if tuple(manifest.get("labels", [])) != LABELS or tuple(model.classes_) != LABELS:
            raise ValueError("Invalid ordered label mapping")
        if getattr(model, "n_features_in_", None) != 52:
            raise ValueError("Estimator feature dimensionality mismatch")
        if not 0 <= manifest.get("threshold", -1) <= 1:
            raise ValueError("Invalid confidence threshold")

    @classmethod
    def load(cls, root, *, trusted_root=Path("model/artifacts")):
        root, trusted_root = Path(root).resolve(), Path(trusted_root).resolve()
        if not root.is_relative_to(trusted_root):
            raise ValueError("Only explicitly trusted local model artifacts may be loaded")
        manifest = json.loads((root / "manifest.json").read_text())
        path = root / "classifier.joblib"
        if sha256(path) != manifest["model_sha256"]:
            raise ValueError("Model artifact checksum mismatch")
        return cls(joblib.load(path), manifest)

    def probabilities(self, matrix, *, feature_version=VERSION):
        if feature_version != VERSION:
            raise ValueError("Incompatible feature version")
        validate_matrix(matrix)
        probability = self.model.predict_proba(matrix)
        if probability.shape != (len(matrix), len(LABELS)) or not np.isfinite(probability).all():
            raise ValueError("Invalid classifier probability output")
        return probability

    def predict_hands(self, hands):
        if hands is None or len(hands) == 0:
            return {"state": "no_hand", "label": None, "confidence": None}
        if len(hands) != 1:
            return {"state": "multiple_hands", "label": None, "confidence": None}
        try:
            points = np.asarray(hands[0], dtype=float)
            if not np.isfinite(points).all() or (points < 0).any() or (points > 1).any():
                raise ValueError("Invalid normalized coordinates")
            vector = features(points)[None, :]
        except (ValueError, TypeError):
            return {"state": "invalid_landmarks", "label": None, "confidence": None}
        probability = self.probabilities(vector)[0]
        index = int(probability.argmax())
        confidence = float(probability[index])
        accepted = confidence >= self.manifest["threshold"]
        return {
            "state": "recognized" if accepted else "unknown",
            "label": LABELS[index] if accepted else None,
            "confidence": confidence,
        }
