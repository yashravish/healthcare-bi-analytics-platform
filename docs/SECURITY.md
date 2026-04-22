# Security & HIPAA-Inspired Safeguards

> The project uses only synthetic data and makes no claim of HIPAA compliance.
> The controls below are inspired by the HIPAA Security Rule and demonstrate
> production-minded patterns.

## What the code does today

| Safeguard                          | Implementation                                                |
| ---------------------------------- | ------------------------------------------------------------- |
| Unique user identification         | `users.email` (UNIQUE)                                        |
| Credential protection              | bcrypt via `passlib`                                          |
| Session/auth                       | Short-lived JWTs signed with env-provided secret              |
| Role-based access control          | `Role` enum + `ROLE_HIERARCHY`, enforced in `require_role`    |
| Least-privilege endpoints          | Exports = analyst+, predictions = clinician+, revenue = finance+ |
| Data minimization in exports       | Viewer-role CSVs mask provider names (`REDACTED`)             |
| Audit controls                     | `audit_logs` table; login success/failure, exports, predictions |
| Integrity of secrets               | `pydantic-settings` loads from env; nothing is hardcoded      |
| Transport readiness                | Deploy behind TLS-terminating proxy (not included in demo)    |
| Input validation                   | Pydantic v2 request models reject malformed payloads          |
| Error hygiene                      | Global middleware returns opaque 500 + `x-request-id`         |

## What would be required for real HIPAA compliance

- Business Associate Agreements with every vendor touching PHI
- Encryption at rest (managed DB with KMS-backed keys)
- Enforced TLS 1.2+ everywhere, HSTS, mutual TLS for service-to-service
- Centralized audit log storage with WORM retention ≥ 6 years
- Formal access reviews and break-glass procedures
- Incident response and breach-notification runbooks
- SOC 2 / HITRUST evidence, penetration tests, threat modeling
- Training, policies, and workforce sanctions for misuse
- De-identification pipelines (Safe Harbor or Expert Determination) before any
  analytics export leaves the boundary

This project is a *shape* for those controls, not a substitute for them.
