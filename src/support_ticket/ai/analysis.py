from dataclasses import asdict
from uuid import uuid4
from sqlalchemy import select
from sqlalchemy.orm import Session
from src.support_ticket.ai.provider import Provider, AnalysisContent, ProviderFailure
from src.support_ticket.ai.prompts import PROMPT_VERSION
from src.support_ticket.orm_models import AnalysisRow
from src.support_ticket.repositories import SQLTicketRepository

class AnalysisService:
  def __init__(self, session: Session, provider: Provider):
    self.session = session
    self.provider = provider

  def analyze_ticket(self, ticket_id: str) -> AnalysisContent:
    ticket = SQLTicketRepository(self.session).get(ticket_id)
    incident = asdict(ticket)
    incident["priority"] = ticket.priority
    self.session.rollback()
    try:
      content = AnalysisContent.model_validate(self.provider.generate(incident, []))
    except ValueError as exc:
      raise ProviderFailure("Invalid model output") from exc
    row = AnalysisRow(analysis_id=str(uuid4()), ticket_id=ticket_id, **content.model_dump(), status="PENDING", model=self.provider.model, prompt_version=PROMPT_VERSION)
    self.session.add(row)
    self.session.commit()
    return row

  def list(self, ticket_id: str):
    SQLTicketRepository(self.session).get(ticket_id)
    return list(self.session.scalars(select(AnalysisRow).where(AnalysisRow.ticket_id == ticket_id)))
