from datetime import datetime, timezone
from sqlalchemy import CheckConstraint, DateTime, String, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column
from src.support_ticket.db import Base

def utc_now():
  return datetime.now(timezone.utc)

class TicketRow(Base):
  __tablename__ = "support_tickets"
  __table_args__ = (
    CheckConstraint("impact BETWEEN 1 AND 3", name="ck_impack"),
    CheckConstraint("urgency BETWEEN 1 AND 3", name="ck_urgency"),
    CheckConstraint("status IN ('OPEN', 'CLOSED')", name="ck_ticket_status"),
  )
  ticket_id: Mapped[str] = mapped_column(String(40), primary_key=True)
  title: Mapped[str] = mapped_column(String(200), nullable=False)
  description: Mapped[str] = mapped_column(Text, nullable=False)
  impact: Mapped[int] = mapped_column(Integer, nullable=False) 
  urgency: Mapped[int] = mapped_column(Integer, nullable=False)
  status: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
  created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
  updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)
