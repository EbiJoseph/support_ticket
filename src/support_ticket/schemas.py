from typing import Annotated
from pydantic import BaseModel, Field, ConfigDict, StringConstraints
from src.support_ticket.models import Status

NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

class TicketCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ticket_id: NonBlank = Field(max_length=40)
    title: NonBlank = Field(max_length=200)
    description: str = Field(max_length=4000)
    impact: int = Field(ge=1, le=3, strict=True)
    urgency: int = Field(ge=1, le=3, strict=True)

class TicketResponse(TicketCreate):
  model_config = ConfigDict(from_attributes=True)
  status: Status
  priority:str

class StatusUpdate(BaseModel):
  model_config = ConfigDict(extra="forbid")
  status: Status