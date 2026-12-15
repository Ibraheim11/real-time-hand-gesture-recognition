"""Bounded sequential sklearn candidates and training-only grouped folds."""

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from model.preprocess import VERSION


def validate_config(config):
    if (
        config.get("seed") != 42
        or config.get("feature_version") != VERSION
        or config.get("feature_dimension") != 52
        or config.get("cv_folds") != 3
        or config.get("selection_metric") != "validation_macro_f1"
    ):
        raise ValueError(
            "Training must preserve seed, features, grouped folds and validation selection"
        )
    if set(config.get("candidates", {})) != {"dummy", "logistic", "forest", "svm", "mlp"}:
        raise ValueError("Five declared candidates required")
    if config.get("tune_top") not in (1, 2):
        raise ValueError("Bounded search tunes at most two candidate families")
    if not 0.9 <= config["minimum_known_validation_coverage"] <= 1:
        raise ValueError("Invalid validation coverage constraint")
    if config["calibration"] != "sigmoid_training_group_oof_ensemble_false":
        raise ValueError("Only training-subject-grouped calibration is supported")
    return config


def estimator(name, params):
    if name == "dummy":
        return DummyClassifier(random_state=42, **params)
    if name == "logistic":
        # sklearn 1.10 alpha is equivalent to 1/C; leave deprecated C unset.
        params = {**params}
        params["alpha"] = 1.0 / params.pop("C")
        return make_pipeline(StandardScaler(), LogisticRegression(random_state=42, **params))
    if name == "forest":
        return RandomForestClassifier(random_state=42, n_jobs=1, **params)
    if name == "svm":
        return make_pipeline(StandardScaler(), SVC(probability=False, random_state=42, **params))
    if name == "mlp":
        params = {**params, "hidden_layer_sizes": tuple(params["hidden_layer_sizes"])}
        return make_pipeline(
            StandardScaler(), MLPClassifier(random_state=42, early_stopping=False, **params)
        )
    raise ValueError("Unsupported candidate")


def grouped_folds(x, y, groups):
    splitter = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=42)
    folds = list(splitter.split(x, y, groups))
    labels = set(y)
    for train, validation in folds:
        if set(groups[train]) & set(groups[validation]):
            raise ValueError("CV subject overlap")
        if set(y[train]) != labels or set(y[validation]) != labels:
            raise ValueError("CV fold missing classes")
    covered = np.concatenate([v for _, v in folds])
    if len(np.unique(covered)) != len(y):
        raise ValueError("Grouped CV does not cover each training row once")
    return folds
