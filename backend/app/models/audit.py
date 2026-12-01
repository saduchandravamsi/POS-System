
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from app.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    audit_id = Column(Integer, primary_key=True, index=True)

    action = Column(String(50), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer, nullable=False)

    reason = Column(Text, nullable=True)
    details = Column(Text, nullable=True)

    # User ID can be added when login is implemented.
    performed_by = Column(String(100), nullable=True)

    action_date = Column(DateTime, nullable=False, default=datetime.utcnow)
