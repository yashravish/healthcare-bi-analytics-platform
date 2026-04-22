"""Train and score the readmission model end-to-end on a tiny synthetic dataset."""

from __future__ import annotations

import os
import tempfile

from app.ml import predict as predict_mod
from app.ml.train import train_and_persist


def test_train_and_predict_roundtrip():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "model.joblib")
        md = train_and_persist(path)

        assert 0.5 <= md.roc_auc <= 1.0, f"ROC AUC unrealistic: {md.roc_auc}"
        assert md.n_train + md.n_test == 20_000

        # patch settings loader to use our tmp path
        predict_mod._load.cache_clear()  # type: ignore[attr-defined]
        from app.core import config as cfg

        original = cfg.get_settings().ml_model_path
        cfg.get_settings().ml_model_path = path  # type: ignore[attr-defined]
        try:
            predict_mod._load.cache_clear()  # type: ignore[attr-defined]
            result = predict_mod.predict_readmission(
                {
                    "age": 78,
                    "sex": "M",
                    "diagnosis_category": "Cardiovascular",
                    "prior_visits_12mo": 4,
                    "comorbidity_count": 5,
                    "payer_type": "Medicare",
                    "length_of_stay_days": 8,
                }
            )
            assert 0.0 <= result["risk_score"] <= 1.0
            assert result["risk_tier"] in {"LOW", "MEDIUM", "HIGH"}
            assert result["disclaimer"]
        finally:
            cfg.get_settings().ml_model_path = original  # type: ignore[attr-defined]
            predict_mod._load.cache_clear()  # type: ignore[attr-defined]


def test_predict_validation_bad_age(client, seeded, auth_token):
    token = auth_token("clinician@example.com")
    resp = client.post(
        "/api/v1/predict/readmission",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "age": -5,
            "sex": "M",
            "diagnosis_category": "Cardiovascular",
            "prior_visits_12mo": 2,
            "comorbidity_count": 3,
            "payer_type": "Medicare",
            "length_of_stay_days": 5,
        },
    )
    assert resp.status_code == 422

