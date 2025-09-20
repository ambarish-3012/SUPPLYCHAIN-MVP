import datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Float, Date, DateTime, ForeignKey, func

class Base(DeclarativeBase):
    pass


class Shipment(Base):
    __tablename__ = "shipments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    po_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    supplier: Mapped[str] = mapped_column(String(100))
    origin_port: Mapped[str] = mapped_column(String(100), index=True)
    dest_port: Mapped[str] = mapped_column(String(100))
    eta_planned: Mapped[datetime.date] = mapped_column(Date)   # ✅ Python type
    value: Mapped[float] = mapped_column(Float)                # ✅ explicit column type
    priority: Mapped[str] = mapped_column(String(1))
    created_at: Mapped[datetime.datetime] = mapped_column(     # ✅ Python type
        DateTime, server_default=func.now()
    )


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    external_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    title: Mapped[str] = mapped_column(String(200))
    summary: Mapped[str] = mapped_column(String(1000))
    date: Mapped[datetime.date] = mapped_column(Date)           # ✅ Python type
    type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    severity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    geo_city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(      # ✅ Python type
        DateTime, server_default=func.now()
    )

    alerts: Mapped[list["Alert"]] = relationship(back_populates="event")


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))
    body: Mapped[str] = mapped_column(String(2000))
    created_at: Mapped[datetime.datetime] = mapped_column(      # ✅ Python type
        DateTime, server_default=func.now()
    )

    event: Mapped["Event"] = relationship(back_populates="alerts")
    impacts: Mapped[list["AlertImpact"]] = relationship(back_populates="alert")


class AlertImpact(Base):
    __tablename__ = "alert_impacts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    alert_id: Mapped[int] = mapped_column(ForeignKey("alerts.id"))
    po_id: Mapped[str] = mapped_column(String(50))
    risk_score: Mapped[float] = mapped_column(Float)
    days_to_eta: Mapped[int] = mapped_column(Integer)

    alert: Mapped["Alert"] = relationship(back_populates="impacts")
