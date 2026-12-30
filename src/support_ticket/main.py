from src.support_ticket.models import Ticket, Status, DuplicateTicket, TicketNotFound, calculate_priority
from src.support_ticket.service import TicketService

def main():
  service = TicketService()

  samples = [
    Ticket("INC-001", "Database failure" , "Connection refused", 3, 3),
    Ticket("INC-002", "API slowdown" , "Requests are slow", 3, 2),
    Ticket("INC-003", "Report Formatting" , "column alignment issue", 1, 2),    

  ]
  for ticket in samples:
    service.create_ticket(ticket)

  print(f"{'ID':<10} {'TITLE':<25} {'PRIORITY':<10} STATUS")
  
  for ticket in service.get_all_tickets():
    print(f"{ticket.ticket_id:<10} {ticket.title:<25} {ticket.priority:<10} {ticket.status.value}")
  service.update_status("INC-001", Status.CLOSED)
  print("Open tickets:", [t.ticket_id for t in service.get_all_tickets(Status.OPEN)])

  assert service.get_ticket("INC-002").priority == "P2"
  expected = [["P4","P4","P3"],["P4","P3","P2"],["P3","P2","P1"]]

  for i in range(1,4):
    for j in range(1,4):
      assert calculate_priority(i,j) == expected[i-1][j-1]

  for operations, error in [
    (lambda:service.create_ticket(samples[0]),DuplicateTicket),
    (lambda: service.get_ticket("MISSINg"), TicketNotFound),
    (lambda: calculate_priority(4,1), ValueError),
  ]:
    try:
      operations()
    except error:
      pass
    else:
      raise AssertionError(f"Expected {error.__name__}")

  print("All day 1 checks passed.")

if __name__ == "__main__":
  main()


