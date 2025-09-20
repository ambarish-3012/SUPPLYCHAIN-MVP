from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from api.database import SessionLocal
from api.models import Event, Alert, AlertImpact
from api.schemas import AlertOut
from api.deps import require_api_key
from api.services import generate_and_persist_alert

router = APIRouter(prefix="/v1/alerts", tags=["alerts"])

def get_db():
    with SessionLocal() as db:
        yield db

@router.post("/from_event/{event_id}", response_model=AlertOut, dependencies=[Depends(require_api_key)])
def create_alert(event_id: int, db: Session = Depends(get_db)):
    ev = db.get(Event, event_id)
    if not ev:
        raise HTTPException(404, "Event not found")
    alert = generate_and_persist_alert(db, ev)
    impacts = db.query(AlertImpact).filter_by(alert_id=alert.id).all()
    return AlertOut(
        id=alert.id, event_id=alert.event_id, body=alert.body, created_at=alert.created_at,
        impacts=[{"po_id": i.po_id, "risk_score": i.risk_score, "days_to_eta": i.days_to_eta} for i in impacts]
    )

@router.get("", dependencies=[Depends(require_api_key)])
def list_alerts(db: Session = Depends(get_db), limit: int = 20):
    return db.query(Alert).order_by(Alert.id.desc()).limit(limit).all()
