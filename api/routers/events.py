from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from api.database import SessionLocal
from api.schemas import EventIn, EventOut
from api.models import Event
from api.deps import require_api_key
from api.services import classify_and_update_event

router = APIRouter(prefix="/v1/events", tags=["events"])

def get_db():
    with SessionLocal() as db:
        yield db

@router.post("", response_model=EventOut, dependencies=[Depends(require_api_key)])
def create_event(payload: EventIn, db: Session = Depends(get_db)):
    ev = Event(title=payload.title, summary=payload.summary, date=payload.date)
    db.add(ev); db.commit(); db.refresh(ev)
    return ev

@router.post("/{event_id}/classify", response_model=EventOut, dependencies=[Depends(require_api_key)])
def classify_event_endpoint(event_id: int, db: Session = Depends(get_db)):
    ev = db.get(Event, event_id)
    if not ev:
        raise HTTPException(404, "Event not found")
    ev = classify_and_update_event(db, ev)
    return ev
