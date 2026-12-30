from dataclasses import replace
from src.support_ticket.models import Ticket, Status, DuplicateTicket, TicketNotFound

class TicketService:
  def __init__(self):
    self._tickets : dict[str, Ticket] = {}

  def create_ticket(self, ticket:Ticket) -> Ticket:
    if ticket.ticket_id in self._tickets:
      raise DuplicateTicket(ticket.ticket_id)
    self._tickets[ticket.ticket_id] = ticket
    return ticket

  def get_all_tickets(self, status: Status | None = None) -> list[Ticket]:
    return [t for t in self._tickets.values() if status is None or t.status == status] 

  def get_ticket(self, ticket_id:str) -> Ticket:
    try:
      return self._tickets[ticket_id]
    except KeyError as exc:
      raise TicketNotFound(ticket_id) from exc

  def update_status(self, ticket_id: str, status:Status) -> Ticket:
    updated = replace(self.get_ticket(ticket_id), status=status)
    self._tickets[ticket_id] = updated
    return updated