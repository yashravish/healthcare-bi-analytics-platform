"""Shared pytest fixtures.

Each test gets its own SQLite database (file under the pytest tmp dir) so
state never leaks between tests and multiple sessions can still coexist.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

os.environ["JWT_SECRET"] = "test-secret"

from app.core.security import hash_password  # noqa: E402
from app.db.session import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.claim import Claim  # noqa: E402
from app.models.diagnosis import Diagnosis, EncounterDiagnosis  # noqa: E402
from app.models.encounter import Encounter  # noqa: E402
from app.models.outcome import Outcome  # noqa: E402
from app.models.patient import Patient  # noqa: E402
from app.models.provider import Provider  # noqa: E402
from app.models.user import User  # noqa: E402


@pytest.fixture()
def engine(tmp_path):
    url = f"sqlite:///{tmp_path.as_posix()}/test.db"
    eng = create_engine(url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=eng)
    yield eng
    eng.dispose()


@pytest.fixture()
def db(engine):
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    session = TestingSession()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture()
def client(engine):
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

    def _override():
        s = TestingSession()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def seeded(db):
    """Insert a tiny but realistic dataset."""
    users = [
        User(email="admin@example.com", full_name="A", role="admin",
             hashed_password=hash_password("Password123!"), is_active=True),
        User(email="analyst@example.com", full_name="B", role="analyst",
             hashed_password=hash_password("Password123!"), is_active=True),
        User(email="clinician@example.com", full_name="C", role="clinician",
             hashed_password=hash_password("Password123!"), is_active=True),
        User(email="viewer@example.com", full_name="D", role="viewer",
             hashed_password=hash_password("Password123!"), is_active=True),
    ]
    db.add_all(users)

    dx = Diagnosis(icd10_code="I50.9", description="Heart failure", category="Cardiovascular")
    db.add(dx)

    prov = Provider(
        npi="1234567890", first_name="Jane", last_name="Doe",
        specialty="Cardiology", department="Cardiology",
    )
    db.add(prov)

    pt = Patient(
        mrn="MRN0000001", first_name="Pat", last_name="Ient",
        date_of_birth=datetime(1950, 1, 1).date(), sex="M",
        primary_payer="Medicare",
    )
    db.add(pt)
    db.commit()

    now = datetime.now(tz=timezone.utc) - timedelta(days=30)
    enc = Encounter(
        patient_id=pt.id, provider_id=prov.id, encounter_type="inpatient",
        department="Cardiology", admission_date=now,
        discharge_date=now + timedelta(days=4), length_of_stay_days=4,
        discharge_disposition="Home", was_readmission_30d=True,
        total_charges=10000,
    )
    db.add(enc)
    db.commit()
    db.add(EncounterDiagnosis(encounter_id=enc.id, diagnosis_id=dx.id, is_primary=True, sequence=1))
    db.add(
        Claim(
            encounter_id=enc.id, claim_number="CLM00000001",
            payer_name="Medicare", payer_type="Medicare",
            submitted_date=now.date(), status="DENIED",
            denial_reason="Missing authorization",
            billed_amount=10000, allowed_amount=0, paid_amount=0, patient_responsibility=0,
        )
    )
    db.add(
        Claim(
            encounter_id=enc.id, claim_number="CLM00000002",
            payer_name="Medicare", payer_type="Medicare",
            submitted_date=now.date(), status="PAID",
            billed_amount=5000, allowed_amount=4000, paid_amount=3800, patient_responsibility=200,
        )
    )
    db.add(Outcome(encounter_id=enc.id, mortality=False, complication=True,
                   patient_satisfaction_score=8, follow_up_scheduled=True))
    db.commit()
    return {"user_admin": users[0], "user_analyst": users[1], "user_viewer": users[3], "encounter": enc}


@pytest.fixture()
def auth_token(client, seeded):
    def _login(email: str, password: str = "Password123!") -> str:
        resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
        assert resp.status_code == 200, resp.text
        return resp.json()["access_token"]

    return _login

