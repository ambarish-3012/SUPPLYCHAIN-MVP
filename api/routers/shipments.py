from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from api.database import SessionLocal
from api.models import Shipment
from api.schemas import ShipmentOut
from api.deps import require_api_key

router = APIRouter(prefix="/v1/shipments", tags=["shipments"])

def get_db():
    with SessionLocal() as db:
        yield db

@router.get("", response_model=list[ShipmentOut], dependencies=[Depends(require_api_key)])
def list_shipments(origin_port: str | None = Query(None), db: Session = Depends(get_db)):
    q = db.query(Shipment)
    if origin_port:
        q = q.filter(Shipment.origin_port.ilike(origin_port))
    return q.order_by(Shipment.eta_planned).limit(200).all()
