from src.support_ticket.models import Ticket, Status
from src.support_ticket.repositories import TicketRepository, MemoryTicketRepository

class TicketService:

  def __init__(self, repository: TicketRepository | None = None):
    self.repository = repository or MemoryTicketRepository()

  def create_ticket(self, ticket: Ticket) -> Ticket:
    return self.repository.add(ticket)

  def get_all_tickets(self, status: Status | None = None) -> list[Ticket]:
    return self.repository.list(status)

  def get_ticket(self, ticket_id: str) -> Ticket:
    return self.repository.get(ticket_id)

  def update_status(self, ticket_id: str, status: Status) -> Ticket:
    return self.repository.update_status(ticket_id, status)
