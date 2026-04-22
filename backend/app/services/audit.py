"""Write-only audit logging helper."""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.audit import AuditLog
from app.models.user import User


def record_event(
    db: Session,
    *,
    user: Optional[User],
    action: str,
    resource: str,
    resource_id: Optional[str] = None,
    ip_address: Optional[str] = None,
    details: Optional[str] = None,
) -> AuditLog:
    entry = AuditLog(
        user_id=user.id if user else None,
        user_email=user.email if user else None,
        action=action,
        resource=resource,
        resource_id=resource_id,
        ip_address=ip_address,
        details=(details or "")[:1000] or None,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
