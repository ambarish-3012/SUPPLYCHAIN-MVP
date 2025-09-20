import csv, json
from datetime import date
from api.database import SessionLocal, init_db
from api.models import Shipment, Event

def seed_shipments(csv_path="data/shipments.csv"):
    with open(csv_path, newline="", encoding="utf-8") as f, SessionLocal() as db:
        reader = csv.DictReader(f)
        for row in reader:
            s = Shipment(
                po_id=row["po_id"],
                supplier=row["supplier"],
                origin_port=row["origin_port"],
                dest_port=row["dest_port"],
                eta_planned=date.fromisoformat(row["eta_planned"]),
                value=float(row["value"]),
                priority=row["priority"]
            )
            db.add(s)
        db.commit()

def seed_events(json_path="data/events.json"):
    with open(json_path, encoding="utf-8") as f, SessionLocal() as db:
        events = json.load(f)
        for e in events:
            ev = Event(
                external_id=e.get("id"),
                title=e["title"],
                summary=e["summary"],
                date=date.fromisoformat(e["date"])
            )
            db.add(ev)
        db.commit()

if __name__ == "__main__":
    init_db()
    seed_shipments()
    seed_events()
    print("✅ MySQL seed complete.")
