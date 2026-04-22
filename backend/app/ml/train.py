"""Train the 30-day readmission risk model on synthetic data.

Run: python -m app.ml.train
"""

from __future__ import annotations

import json
import os
import random
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from app.ml.features import (
    CATEGORICAL_FEATURES,
    DIAGNOSIS_CATEGORIES,
    NUMERIC_FEATURES,
    PAYER_TYPES,
    TARGET,
    ModelMetadata,
)

RNG = np.random.default_rng(42)
random.seed(42)


def _synth_dataset(n: int = 20_000) -> pd.DataFrame:
    """Synthesize plausible feature/label pairs.

    This is intentionally mock data: the label is a noisy function of the features
    with domain-plausible directions (older age, more comorbidities, longer LOS,
    Medicare payer, oncology/cardiovascular categories trend toward higher risk).
    """
    age = RNG.integers(18, 95, size=n)
    sex = RNG.choice(["M", "F"], size=n)
    prior = RNG.integers(0, 10, size=n)
    comorb = RNG.integers(0, 8, size=n)
    los = RNG.integers(0, 15, size=n)
    dx = RNG.choice(DIAGNOSIS_CATEGORIES, size=n)
    payer = RNG.choice(PAYER_TYPES, size=n, p=[0.45, 0.20, 0.30, 0.05])

    logit = (
        -3.0
        + 0.03 * (age - 50)
        + 0.25 * prior
        + 0.30 * comorb
        + 0.08 * los
        + np.where(payer == "Medicare", 0.4, 0.0)
        + np.where(np.isin(dx, ["Cardiovascular", "Oncology", "Renal"]), 0.5, 0.0)
        + RNG.normal(0, 0.4, size=n)
    )
    p = 1 / (1 + np.exp(-logit))
    y = (RNG.random(n) < p).astype(int)

    return pd.DataFrame(
        {
            "age": age,
            "sex": sex,
            "prior_visits_12mo": prior,
            "comorbidity_count": comorb,
            "length_of_stay_days": los,
            "diagnosis_category": dx,
            "payer_type": payer,
            TARGET: y,
        }
    )


def build_pipeline() -> Pipeline:
    preprocess = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        min_samples_leaf=20,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )
    return Pipeline([("preprocess", preprocess), ("model", model)])


def train_and_persist(output_path: str) -> ModelMetadata:
    df = _synth_dataset(20_000)
    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    proba = pipeline.predict_proba(X_test)[:, 1]
    pred = (proba >= 0.5).astype(int)

    rf: RandomForestClassifier = pipeline.named_steps["model"]
    ohe_names = pipeline.named_steps["preprocess"].named_transformers_["cat"].get_feature_names_out(
        CATEGORICAL_FEATURES
    )
    feature_names = NUMERIC_FEATURES + list(ohe_names)
    importance = dict(sorted(zip(feature_names, rf.feature_importances_), key=lambda kv: -kv[1])[:15])

    metadata = ModelMetadata(
        version="1.0.0",
        trained_at=datetime.now(tz=timezone.utc).isoformat(),
        roc_auc=float(roc_auc_score(y_test, proba)),
        accuracy=float(accuracy_score(y_test, pred)),
        precision=float(precision_score(y_test, pred, zero_division=0)),
        recall=float(recall_score(y_test, pred, zero_division=0)),
        f1=float(f1_score(y_test, pred, zero_division=0)),
        n_train=int(len(X_train)),
        n_test=int(len(X_test)),
        feature_importance={k: float(v) for k, v in importance.items()},
    )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    joblib.dump({"pipeline": pipeline, "metadata": asdict(metadata)}, output_path)

    Path(output_path).with_suffix(".metadata.json").write_text(
        json.dumps(asdict(metadata), indent=2)
    )

    return metadata


if __name__ == "__main__":
    from app.core.config import get_settings

    md = train_and_persist(get_settings().ml_model_path)
    print(json.dumps(asdict(md), indent=2))
