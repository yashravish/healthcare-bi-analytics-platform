"""Role definitions and RBAC helpers."""

from enum import Enum


class Role(str, Enum):
    ADMIN = "admin"
    ANALYST = "analyst"
    CLINICIAN = "clinician"
    FINANCE = "finance"
    VIEWER = "viewer"


ROLE_HIERARCHY: dict[Role, set[Role]] = {
    Role.ADMIN: {Role.ADMIN, Role.ANALYST, Role.CLINICIAN, Role.FINANCE, Role.VIEWER},
    Role.ANALYST: {Role.ANALYST, Role.VIEWER},
    Role.CLINICIAN: {Role.CLINICIAN, Role.VIEWER},
    Role.FINANCE: {Role.FINANCE, Role.VIEWER},
    Role.VIEWER: {Role.VIEWER},
}


def role_can_access(user_role: Role, required: Role) -> bool:
    """Return True if `user_role` satisfies the `required` role."""
    return required in ROLE_HIERARCHY.get(user_role, set())
