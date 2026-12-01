
from sqlalchemy.orm import Session

from app.models.audit import AuditLog


def record_audit(
    db: Session,
    action: str,
    entity_type: str,
    entity_id: int,
    reason: str,
    details: str | None = None,
    performed_by: str = "owner"
):
    log = AuditLog(
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        reason=reason,
        details=details,
        performed_by=performed_by
    )

    db.add(log)
    return log
