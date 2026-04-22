"""Readmission risk inference service."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

import joblib
import pandas as pd

from app.core.config import get_settings
from app.ml.features import CATEGORICAL_FEATURES, NUMERIC_FEATURES

DISCLAIMER = (
    "This model is trained on fully synthetic data for demonstration purposes only. "
    "It is not a clinical decision-support tool and must not be used to guide real patient care."
)


def _risk_tier(score: float) -> str:
    if score >= 0.66:
        return "HIGH"
    if score >= 0.33:
        return "MEDIUM"
    return "LOW"


@lru_cache(maxsize=1)
def _load() -> dict[str, Any] | None:
    path = get_settings().ml_model_path
    if not os.path.exists(path):
        return None
    return joblib.load(path)


def predict_readmission(payload: dict[str, Any]) -> dict[str, Any]:
    bundle = _load()
    if bundle is None:
        raise RuntimeError(
            "Readmission model artifact not found. Run `python -m app.ml.train` first."
        )
    pipeline = bundle["pipeline"]
    metadata = bundle["metadata"]

    frame = pd.DataFrame([{k: payload[k] for k in NUMERIC_FEATURES + CATEGORICAL_FEATURES}])
    proba = float(pipeline.predict_proba(frame)[0, 1])

    top_features = list(metadata.get("feature_importance", {}).keys())[:5]

    return {
        "risk_score": round(proba, 4),
        "risk_tier": _risk_tier(proba),
        "contributing_features": top_features,
        "model_version": metadata["version"],
        "disclaimer": DISCLAIMER,
    }
