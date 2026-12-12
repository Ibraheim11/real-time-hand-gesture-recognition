"""Tiny synthetic sklearn/Joblib infrastructure check; no gesture model metrics."""

import sys
from pathlib import Path

import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def run(destination: Path) -> None:
    x = np.array([[-3.0, -2.0], [-2.0, -1.0], [2.0, 1.0], [3.0, 2.0]])
    y = np.array([0, 0, 1, 1])
    pipeline = make_pipeline(StandardScaler(), LogisticRegression(random_state=42))
    pipeline.fit(x, y)
    before = pipeline.predict(x)
    np.testing.assert_array_equal(before, y)
    joblib.dump(pipeline, destination)
    restored = joblib.load(destination)
    np.testing.assert_array_equal(restored.predict(x), before)
    np.testing.assert_allclose(restored.predict_proba(x), pipeline.predict_proba(x))
    print("synthetic-serialization-ok")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
