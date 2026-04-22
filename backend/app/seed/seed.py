"""Seed the database with synthetic healthcare-style data.

Run: python -m app.seed.seed
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

from faker import Faker
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.init_db import create_all
from app.db.session import SessionLocal
from app.models.claim import Claim
from app.models.diagnosis import Diagnosis, EncounterDiagnosis
from app.models.encounter import Encounter
from app.models.outcome import Outcome
from app.models.patient import Patient
from app.models.procedure import EncounterProcedure, Procedure
from app.models.provider import Provider
from app.models.user import User

fake = Faker()
Faker.seed(42)
random.seed(42)


DEPARTMENTS = [
    "Emergency",
    "Cardiology",
    "Oncology",
    "Orthopedics",
    "Internal Medicine",
    "Pediatrics",
    "Obstetrics",
    "Neurology",
]

SPECIALTIES = [
    "Family Medicine",
    "Internal Medicine",
    "Cardiology",
    "Oncology",
    "Orthopedic Surgery",
    "Neurology",
    "Emergency Medicine",
    "Pediatrics",
    "Obstetrics & Gynecology",
]

PAYERS = [
    ("Medicare", "Medicare"),
    ("Medicaid", "Medicaid"),
    ("Blue Cross Blue Shield", "Commercial"),
    ("UnitedHealthcare", "Commercial"),
    ("Aetna", "Commercial"),
    ("Cigna", "Commercial"),
    ("Self Pay", "Self-Pay"),
]

DIAGNOSES = [
    ("I10", "Essential hypertension", "Cardiovascular"),
    ("I25.10", "Atherosclerotic heart disease", "Cardiovascular"),
    ("I50.9", "Heart failure, unspecified", "Cardiovascular"),
    ("J44.9", "COPD, unspecified", "Respiratory"),
    ("J18.9", "Pneumonia, unspecified", "Respiratory"),
    ("J45.909", "Asthma, unspecified", "Respiratory"),
    ("E11.9", "Type 2 diabetes mellitus", "Endocrine"),
    ("E78.5", "Hyperlipidemia, unspecified", "Endocrine"),
    ("N18.9", "Chronic kidney disease, unspecified", "Renal"),
    ("N39.0", "Urinary tract infection", "Infectious"),
    ("A41.9", "Sepsis, unspecified organism", "Infectious"),
    ("M54.5", "Low back pain", "Musculoskeletal"),
    ("M17.11", "Osteoarthritis of right knee", "Musculoskeletal"),
    ("G40.909", "Epilepsy, unspecified", "Neurological"),
    ("I63.9", "Cerebral infarction, unspecified", "Neurological"),
    ("C50.911", "Malignant neoplasm of right breast", "Oncology"),
    ("C34.90", "Malignant neoplasm of lung", "Oncology"),
    ("K21.9", "GERD without esophagitis", "Gastrointestinal"),
    ("K92.2", "GI hemorrhage, unspecified", "Gastrointestinal"),
    ("R07.9", "Chest pain, unspecified", "Other"),
]

PROCEDURES = [
    ("99223", "Initial hospital care, high complexity", "Evaluation & Management"),
    ("99285", "Emergency department visit, high severity", "Evaluation & Management"),
    ("93000", "Electrocardiogram, complete", "Diagnostic"),
    ("71046", "Chest X-ray, 2 views", "Imaging"),
    ("70553", "MRI brain with and without contrast", "Imaging"),
    ("45378", "Diagnostic colonoscopy", "Endoscopy"),
    ("29881", "Arthroscopy, knee, meniscectomy", "Surgery"),
    ("36415", "Venipuncture for specimen collection", "Laboratory"),
    ("80053", "Comprehensive metabolic panel", "Laboratory"),
    ("85025", "CBC with differential", "Laboratory"),
]

USERS = [
    ("admin@hbi.local", "Admin User", "admin", "ChangeMe123!"),
    ("analyst@hbi.local", "Alex Analyst", "analyst", "ChangeMe123!"),
    ("clinician@hbi.local", "Casey Clinician", "clinician", "ChangeMe123!"),
    ("finance@hbi.local", "Finley Finance", "finance", "ChangeMe123!"),
    ("viewer@hbi.local", "Val Viewer", "viewer", "ChangeMe123!"),
]


def _seed_users(db: Session) -> None:
    if db.query(User).count() > 0:
        return
    for email, name, role, pwd in USERS:
        db.add(
            User(
                email=email,
                full_name=name,
                role=role,
                hashed_password=hash_password(pwd),
                is_active=True,
            )
        )
    db.commit()


def _seed_reference(db: Session) -> tuple[list[Diagnosis], list[Procedure]]:
    dxs = []
    for code, desc, cat in DIAGNOSES:
        obj = db.query(Diagnosis).filter_by(icd10_code=code).one_or_none()
        if not obj:
            obj = Diagnosis(icd10_code=code, description=desc, category=cat)
            db.add(obj)
        dxs.append(obj)

    procs = []
    for code, desc, cat in PROCEDURES:
        obj = db.query(Procedure).filter_by(cpt_code=code).one_or_none()
        if not obj:
            obj = Procedure(cpt_code=code, description=desc, category=cat)
            db.add(obj)
        procs.append(obj)
    db.commit()
    return dxs, procs


def _seed_providers(db: Session, n: int = 25) -> list[Provider]:
    if db.query(Provider).count() >= n:
        return db.query(Provider).all()
    providers = []
    for _ in range(n):
        p = Provider(
            npi=str(fake.random_number(digits=10, fix_len=True)),
            first_name=fake.first_name(),
            last_name=fake.last_name(),
            specialty=random.choice(SPECIALTIES),
            department=random.choice(DEPARTMENTS),
        )
        db.add(p)
        providers.append(p)
    db.commit()
    return providers


def _seed_patients(db: Session, n: int = 2000) -> list[Patient]:
    existing = db.query(Patient).count()
    if existing >= n:
        return db.query(Patient).limit(n).all()
    patients = []
    for i in range(existing, n):
        sex = random.choice(["M", "F"])
        p = Patient(
            mrn=f"MRN{i:07d}",
            first_name=fake.first_name_male() if sex == "M" else fake.first_name_female(),
            last_name=fake.last_name(),
            date_of_birth=fake.date_of_birth(minimum_age=1, maximum_age=95),
            sex=sex,
            race=random.choice(["White", "Black", "Asian", "Other", "Unknown"]),
            ethnicity=random.choice(["Hispanic", "Non-Hispanic", "Unknown"]),
            zip_code=fake.zipcode(),
            primary_payer=random.choice(PAYERS)[0],
        )
        db.add(p)
        patients.append(p)
    db.commit()
    return db.query(Patient).all()


def _seed_encounters(
    db: Session,
    patients: list[Patient],
    providers: list[Provider],
    diagnoses: list[Diagnosis],
    procedures: list[Procedure],
    n: int = 8000,
) -> None:
    if db.query(Encounter).count() >= n:
        return

    now = datetime.now(tz=timezone.utc)
    start_window = now - timedelta(days=2 * 365)

    for i in range(n):
        pt = random.choice(patients)
        pr = random.choice(providers)
        etype = random.choices(
            ["inpatient", "outpatient", "ed"], weights=[0.25, 0.6, 0.15], k=1
        )[0]
        dept = pr.department

        admit = start_window + timedelta(
            seconds=random.randint(0, int((now - start_window).total_seconds()))
        )
        if etype == "inpatient":
            los = random.randint(1, 14)
        elif etype == "ed":
            los = random.choice([0, 0, 0, 1])
        else:
            los = 0
        discharge = admit + timedelta(days=los)

        readmit = random.random() < 0.12 if etype == "inpatient" else random.random() < 0.03

        total_charges = round(random.uniform(250, 45000), 2)

        enc = Encounter(
            patient_id=pt.id,
            provider_id=pr.id,
            encounter_type=etype,
            department=dept,
            admission_date=admit,
            discharge_date=discharge,
            length_of_stay_days=los,
            discharge_disposition=random.choice(
                ["Home", "SNF", "Home Health", "Expired", "AMA", "Transfer"]
            ),
            was_readmission_30d=readmit,
            total_charges=total_charges,
        )
        db.add(enc)
        db.flush()

        primary = random.choice(diagnoses)
        db.add(
            EncounterDiagnosis(
                encounter_id=enc.id, diagnosis_id=primary.id, is_primary=True, sequence=1
            )
        )
        for seq, dx in enumerate(random.sample(diagnoses, k=random.randint(0, 3)), start=2):
            if dx.id == primary.id:
                continue
            db.add(
                EncounterDiagnosis(
                    encounter_id=enc.id, diagnosis_id=dx.id, is_primary=False, sequence=seq
                )
            )

        for proc in random.sample(procedures, k=random.randint(1, 4)):
            db.add(
                EncounterProcedure(
                    encounter_id=enc.id,
                    procedure_id=proc.id,
                    performed_at=admit + timedelta(hours=random.randint(0, max(los * 24, 6))),
                    charge_amount=round(random.uniform(50, 3500), 2),
                )
            )

        payer_name, payer_type = random.choice(PAYERS)
        denied = random.random() < 0.10
        status = "DENIED" if denied else random.choice(["PAID", "PAID", "PARTIAL", "PENDING"])
        billed = total_charges
        if status == "DENIED":
            allowed = 0.0
            paid = 0.0
        elif status == "PARTIAL":
            allowed = round(billed * random.uniform(0.4, 0.7), 2)
            paid = round(allowed * random.uniform(0.7, 0.95), 2)
        elif status == "PENDING":
            allowed = 0.0
            paid = 0.0
        else:
            allowed = round(billed * random.uniform(0.5, 0.85), 2)
            paid = round(allowed * random.uniform(0.85, 1.0), 2)
        patient_resp = max(round(allowed - paid, 2), 0.0)

        db.add(
            Claim(
                encounter_id=enc.id,
                claim_number=f"CLM{i:08d}",
                payer_name=payer_name,
                payer_type=payer_type,
                submitted_date=(discharge + timedelta(days=random.randint(0, 14))).date(),
                status=status,
                denial_reason=(
                    random.choice(
                        [
                            "Missing authorization",
                            "Non-covered service",
                            "Invalid diagnosis code",
                            "Duplicate claim",
                            "Coordination of benefits",
                        ]
                    )
                    if denied
                    else None
                ),
                billed_amount=billed,
                allowed_amount=allowed,
                paid_amount=paid,
                patient_responsibility=patient_resp,
            )
        )

        db.add(
            Outcome(
                encounter_id=enc.id,
                mortality=random.random() < 0.01,
                complication=random.random() < 0.07,
                patient_satisfaction_score=random.randint(1, 10),
                follow_up_scheduled=random.random() < 0.6,
            )
        )

        if i % 500 == 0 and i > 0:
            db.commit()
    db.commit()


def run(encounter_count: int = 8000, patient_count: int = 2000) -> None:
    create_all()
    with SessionLocal() as db:
        _seed_users(db)
        dxs, procs = _seed_reference(db)
        providers = _seed_providers(db)
        patients = _seed_patients(db, n=patient_count)
        _seed_encounters(db, patients, providers, dxs, procs, n=encounter_count)


if __name__ == "__main__":
    run()
    print("Seed complete.")
