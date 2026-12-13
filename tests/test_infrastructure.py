"""Infrastructure checks only; synthetic outputs are not project model metrics."""

import importlib.metadata
import subprocess
import sys

import cv2
import joblib
import numpy as np
import pandas as pd
import pytest
from scipy.linalg import solve

from model.predict import predict_gesture
from scripts.check_notebook import execute_smoke_notebook
from scripts.check_streamlit import check as check_streamlit


@pytest.mark.parametrize(
    "name",
    [
        "numpy",
        "pandas",
        "scipy",
        "sklearn",
        "joblib",
        "mediapipe",
        "matplotlib",
        "seaborn",
        "cv2",
        "streamlit",
        "streamlit_webrtc",
        "av",
        "PIL",
        "jupyter",
        "ipykernel",
        "nbconvert",
        "pytest",
        "pytest_cov",
        "ruff",
    ],
)
def test_mandatory_import(name):
    result = subprocess.run(
        [sys.executable, "-c", "import importlib,sys; importlib.import_module(sys.argv[1])", name],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_interpreter_and_opencv_provider():
    assert sys.version_info[:2] == (3, 12)
    providers = {d.metadata["Name"].lower() for d in importlib.metadata.distributions()}
    opencv = providers & {
        "opencv-python",
        "opencv-contrib-python",
        "opencv-python-headless",
        "opencv-contrib-python-headless",
    }
    assert opencv == {"opencv-contrib-python"}


def test_numerical_and_dataframe_operations():
    np.testing.assert_allclose(solve(np.eye(2), np.array([2.0, 3.0])), [2.0, 3.0])
    frame = pd.DataFrame({"class": ["a", "a", "b"], "value": [1, 3, 8]})
    assert frame.groupby("class")["value"].mean().to_dict() == {"a": 2.0, "b": 8.0}


def test_opencv_processing():
    rgb = np.zeros((24, 32, 3), dtype=np.uint8)
    rgb[:, :, 0] = 255
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    assert gray.shape == (24, 32)
    assert np.unique(gray).tolist() == [76]
    ok, encoded = cv2.imencode(".png", rgb)
    assert ok
    np.testing.assert_array_equal(cv2.imdecode(encoded, cv2.IMREAD_COLOR), rgb)


def test_synthetic_pipeline_serialization(tmp_path):
    # Bound a native-library hang without hiding it or preventing unrelated checks.
    result = subprocess.run(
        [sys.executable, "-m", "scripts.synthetic_smoke", str(tmp_path / "synthetic.joblib")],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "synthetic-serialization-ok" in result.stdout


def test_joblib_array_roundtrip(tmp_path):
    payload = {"purpose": "infrastructure only", "values": np.arange(6).reshape(2, 3)}
    destination = tmp_path / "array.joblib"
    joblib.dump(payload, destination)
    restored = joblib.load(destination)
    assert restored["purpose"] == payload["purpose"]
    np.testing.assert_array_equal(restored["values"], payload["values"])


def test_no_fabricated_predictions():
    result = predict_gesture(np.zeros((21, 2)))
    assert result["state"] in {"model_unavailable", "invalid_landmarks"}
    assert result["label"] is None and result["confidence"] is None


def test_application_startup_contract():
    result = check_streamlit()
    assert result["script_finished"]
    assert result["model_available"] != result["model_unavailable_warning"]
    assert result["camera_error"] or result["component_names"]


def test_jupyter_execution(tmp_path):
    result = execute_smoke_notebook(tmp_path / "smoke.ipynb")
    assert result["result"] == "PASS"
