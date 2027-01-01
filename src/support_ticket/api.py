from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from src.support_ticket.models import Ticket, Status,DuplicateTicket, TicketNotFound
from src.support_ticket.schemas import AnalysisResponse, TicketCreate, TicketResponse, StatusUpdate
from src.support_ticket.service import TicketService
from src.support_ticket.db import get_db
from src.support_ticket.repositories import SQLTicketRepository
from sqlalchemy.orm import Session

from src.support_ticket.ai.provider import Provider, ProviderFailure, ProviderTimeout, get_provider
from src.support_ticket.ai.analysis import AnalysisService
from src.support_ticket.schemas import AnalysisResponse



app = FastAPI(title="Support Ticket API", version="2.0")

def get_service(session: Session = Depends(get_db)) -> TicketService:
  return TicketService(repository=SQLTicketRepository(session))

@app.exception_handler(TicketNotFound)
async def not_found(request:Request, exc:TicketNotFound):
  return JSONResponse(status_code=404, content={"detail":"Ticket not found"})

@app.exception_handler(DuplicateTicket)
async def duplicate_ticket(request:Request, exc:DuplicateTicket):
  return JSONResponse(status_code=409, content={"detail":"Ticket ID already exists"})

@app.get("/health")
def health():
  return {"status":"ok"}

@app.post("/tickets", response_model = TicketResponse, status_code=201)
def create_ticket(body: TicketCreate, svc:TicketService=Depends(get_service)):
  return svc.create_ticket(Ticket(**body.model_dump()))

@app.get("/tickets",response_model=list[TicketResponse])
def list_tickets(status:Status | None = None, svc:TicketService = Depends(get_service)):
  return svc.get_all_tickets(status)

@app.get("/tickets/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id:str, svc:TicketService = Depends(get_service)):
  return svc.get_ticket(ticket_id)

@app.patch("/tickets/{ticket_id}/status", response_model=TicketResponse)
def update_ticket_status(ticket_id:str, body:StatusUpdate, svc:TicketService = Depends(get_service)):
  return svc.update_status(ticket_id, body.status)


@app.exception_handler(ProviderFailure)
async def provider_failure(request:Request, exc:ProviderFailure):
  return JSONResponse(status_code=504 if isinstance(exc, ProviderTimeout) else 502, content={"detail":str(exc)})

@app.post("/tickets/{ticket_id}/analyze", response_model=AnalysisResponse, status_code=201)
def analyze_ticket(ticket_id:str, session = Depends(get_db), provider:Provider=Depends(get_provider)):
  return AnalysisService(session, provider).analyze_ticket(ticket_id)

@app.get("/tickets/{ticket_id}/analyses", response_model=list[AnalysisResponse])
def list_analysis(ticket_id:str, session = Depends(get_db)):
  return AnalysisService(session, None).list(ticket_id) 
