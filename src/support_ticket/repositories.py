from typing import Protocol
from dataclasses import replace
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from src.support_ticket.models import Ticket, Status, DuplicateTicket, TicketNotFound
from src.support_ticket.orm_models import TicketRow

class TicketRepository(Protocol):
  def add(self, ticket: Ticket) -> Ticket: ...
  def list(self, status: Status | None = None) -> list[Ticket]: ...
  def get(self, ticket_id: str) -> Ticket: ...
  def update_status(self, ticket_id: str, status: Status) -> Ticket: ...

class MemoryTicketRepository:
  def __init__(self):
    self._tickets : dict[str, Ticket] = {}

  def add(self, ticket):
    if ticket.ticket_id in self._tickets:
      raise DuplicateTicket(ticket.ticket_id)
    self._tickets[ticket.ticket_id] = ticket
    return ticket

  def list(self, status: Status | None = None) -> list[Ticket]:
    return [t for t in self._tickets.values() if status is None or t.status == status]

  def get(self, ticket_id):
    if ticket_id not in self._tickets:
      raise TicketNotFound(ticket_id)
    return self._tickets[ticket_id]

  def update_status(self, ticket_id, status):
    ticket = replace(self.get(ticket_id), status=status)
    self._tickets[ticket_id] = ticket
    return ticket


class SQLTicketRepository:
  def __init__(self, session: Session):
    self.session = session

  @staticmethod
  def to_domain(row: TicketRow) -> Ticket:
    return Ticket(
      row.ticket_id,
      row.title, row.description,
      row.impact, row.urgency,
      Status(row.status)
    )

  def add(self,ticket):
    row = TicketRow(
      ticket_id=ticket.ticket_id,
      title=ticket.title,
      description=ticket.description,
      impact=ticket.impact,
      urgency=ticket.urgency,
      status=ticket.status.value
    )
    self.session.add(row)
    try:
      self.session.commit()
    except IntegrityError as exc:
      self.session.rollback()
      if self.sesssion.get(TicketRow, ticket.ticket_id) is not None:
        raise DuplicateTicket(ticket.ticket_id) from exc
      raise
    return self.to_domain(row)

  def list(self, status: Status | None = None) -> list[Ticket]:
    query = select(TicketRow).order_by(TicketRow.ticket_id)
    if status is not None:
      query = query.where(TicketRow.status == status.value)
    return [self.to_domain(row) for row in self.session.scalars(query)]

  def get(self, ticket_id):
    row = self.session.get(TicketRow, ticket_id)
    if row is None:
      raise TicketNotFound(ticket_id)
    return self.to_domain(row)

  def update_status(self, ticket_id, status):
    row = self.session.get(TicketRow, ticket_id)
    if row is None:
      raise TicketNotFound(ticket_id)
    row.status = status.value
    self.session.commit()
    return self.to_domain(row)