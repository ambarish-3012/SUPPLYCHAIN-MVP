from sqlalchemy.orm import Session
from orchestrator import classify_event, retrieve_evidence, explain_alert
from tools.score_risk import score_risk
from api.models import Event, Shipment, Alert, AlertImpact

def classify_and_update_event(db: Session, event: Event) -> Event:
    cls = classify_event({"title": event.title, "summary": event.summary})
    event.type = cls.get("type")
    event.severity = cls.get("severity")
    event.geo_city = cls.get("geo_city")
    event.confidence = cls.get("confidence")
    db.add(event); db.commit(); db.refresh(event)
    return event

def generate_and_persist_alert(db: Session, event: Event) -> Alert:
    # Impacted shipments by origin city
    shipments = db.query(Shipment).filter(Shipment.origin_port.ilike(event.geo_city)).all() if event.geo_city else []
    shipment_dicts = [dict(po_id=s.po_id, supplier=s.supplier, origin_port=s.origin_port,
                           dest_port=s.dest_port, eta_planned=str(s.eta_planned),
                           value=s.value, priority=s.priority) for s in shipments]
    # Risk scores
    scored = score_risk({"severity": event.severity or 3}, shipment_dicts)
    # RAG evidence
    query = f"{event.geo_city} port disruption delay" if event.geo_city else event.title
    docs = retrieve_evidence(query)
    # Alert text
    body = explain_alert({"title": event.title, "summary": event.summary}, scored, docs)
    # Persist
    alert = Alert(event_id=event.id, body=body)
    db.add(alert); db.commit(); db.refresh(alert)
    for s in scored:
        db.add(AlertImpact(alert_id=alert.id, po_id=s["po_id"],
                           risk_score=float(s["risk_score"]), days_to_eta=int(s["days_to_eta"])))
    db.commit(); db.refresh(alert)
    return alert
