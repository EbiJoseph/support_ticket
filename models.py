from dataclasses import dataclass
from enum import Enum

class Status(str,Enum):
  OPEN = "OPEN"
  CLOSED = "CLOSED"

class TicketNotFound(Exception):
  pass

class DuplicateTicket(Exception):
  pass

def calculate_priority(impact:int, urgency:int) -> str:
  if type(impact) is not int or type(urgency) is not int:
    raise ValueError("Impact and urgency must be integers")
  if not (1 <= impact <=3 and 1<= urgency <= 3):
    raise ValueError("Impact and urgency must be between 1 and 3")

  score = impact * urgency
  if score == 9:
    return "P1"
  elif score == 6:
    return "P2"
  elif score >= 3:
    return "P3"
  else:
    return "P4"

@dataclass(frozen=True)
class Ticket:
  ticket_id : str
  title: str
  description : str
  impact: int
  urgency : int
  status: Status = Status.OPEN

  def __post__init(self):
    if not self.ticket_id.strip() or not self.title.strip():
      raise ValueError("Ticket ID and title cannot be blank")
    if len(self.ticket_id) > 40 or len(self.title) > 200 or len(self.description) >4000:
      raise ValueError("Ticet fields exceed allowed length")
    if not isinstance(self.status, Status):
      raise ValueError("Invalid status")
    calculate_priority(self.impact, self.urgency)

  @property
  def priority(self) -> str:
    return (calculate_priority(self.impact, self.urgency))