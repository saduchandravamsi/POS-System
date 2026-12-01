
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.audit import AuditLog


router = APIRouter(
    prefix="/api/audit",
    tags=["Audit Logs"]
)


@router.get("/")
def get_audit_logs(
    limit: int = 100,
    db: Session = Depends(get_db)
):
    limit = max(1, min(limit, 500))

    logs = (
        db.query(AuditLog)
        .order_by(AuditLog.action_date.desc())
        .limit(limit)
        .all()
    )

    return logs
