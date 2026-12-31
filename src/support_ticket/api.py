from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from src.support_ticket.models import Ticket, Status,DuplicateTicket, TicketNotFound
from src.support_ticket.schemas import TicketCreate, TicketResponse, StatusUpdate
from src.support_ticket.service import TicketService
from src.support_ticket.db import get_db
from src.support_ticket.repositories import SQLTicketRepository
from sqlalchemy.orm import Session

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