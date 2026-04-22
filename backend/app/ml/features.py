"""Feature configuration for the readmission model."""

from dataclasses import dataclass, field

NUMERIC_FEATURES: list[str] = [
    "age",
    "prior_visits_12mo",
    "comorbidity_count",
    "length_of_stay_days",
]

CATEGORICAL_FEATURES: list[str] = [
    "sex",
    "diagnosis_category",
    "payer_type",
]

TARGET = "readmitted_30d"

DIAGNOSIS_CATEGORIES = [
    "Cardiovascular",
    "Respiratory",
    "Endocrine",
    "Infectious",
    "Musculoskeletal",
    "Neurological",
    "Oncology",
    "Renal",
    "Gastrointestinal",
    "Other",
]

PAYER_TYPES = ["Medicare", "Medicaid", "Commercial", "Self-Pay"]


@dataclass
class ModelMetadata:
    version: str
    trained_at: str
    roc_auc: float
    accuracy: float
    precision: float
    recall: float
    f1: float
    n_train: int
    n_test: int
    feature_importance: dict[str, float] = field(default_factory=dict)
