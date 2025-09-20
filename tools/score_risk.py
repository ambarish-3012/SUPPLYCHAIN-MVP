from datetime import date

def score_risk(event_cls: dict, shipments: list[dict]) -> list[dict]:
    severity = float(event_cls.get("severity", 3))
    out = []
    for s in shipments:
        # days_to_eta
        eta = s.get("eta_planned")
        if isinstance(eta, str):
            y,m,d = map(int, eta.split("-"))
            eta_date = date(y,m,d)
        else:
            eta_date = eta
        days_to_eta = (eta_date - date.today()).days
        # weights
        value = float(s.get("value", 0))
        value_w = 0.7 if value <= 200000 else (1.0 if value <= 400000 else 1.3)
        time_w  = 1.5 if days_to_eta <= 5 else (1.2 if days_to_eta <= 14 else 0.8)
        risk = round(severity * value_w * time_w, 2)
        out.append({**s, "days_to_eta": days_to_eta, "risk_score": risk})
    out.sort(key=lambda x: x["risk_score"], reverse=True)
    return out
