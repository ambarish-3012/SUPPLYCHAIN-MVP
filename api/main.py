from fastapi import FastAPI
from .routers import events, shipments, alerts
from .database import init_db

app = FastAPI(title="Supply Chain Risk API", version="0.1.0")

@app.on_event("startup")
def on_startup():
    init_db()

app.include_router(events.router)
app.include_router(shipments.router)
app.include_router(alerts.router)
