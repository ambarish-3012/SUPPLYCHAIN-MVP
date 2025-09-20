from pydantic import BaseModel
from datetime import date, datetime
from typing import List, Optional

class EventIn(BaseModel):
    title: str
    summary: str
    date: date

class EventOut(BaseModel):
    id: int
    title: str
    summary: str
    date: date
    type: Optional[str] = None
    severity: Optional[int] = None
    geo_city: Optional[str] = None
    confidence: Optional[float] = None

class ShipmentOut(BaseModel):
    po_id: str
    supplier: str
    origin_port: str
    dest_port: str
    eta_planned: date
    value: float
    priority: str

class AlertImpactOut(BaseModel):
    po_id: str
    risk_score: float
    days_to_eta: int

class AlertOut(BaseModel):
    id: int
    event_id: int
    body: str
    created_at: datetime
    impacts: List[AlertImpactOut]
