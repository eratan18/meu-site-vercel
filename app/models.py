import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class BetStatus(str, enum.Enum):
    open = "OPEN"
    win = "WIN"
    loss = "LOSS"
    void = "VOID"


class Bet(Base):
    __tablename__ = "bets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    casa_aposta: Mapped[str] = mapped_column(String(120))
    esporte: Mapped[str] = mapped_column(String(80))
    liga: Mapped[str] = mapped_column(String(120))
    event: Mapped[str] = mapped_column(String(200))
    home_team: Mapped[str] = mapped_column(String(120))
    away_team: Mapped[str] = mapped_column(String(120))
    market: Mapped[str] = mapped_column(String(120))
    odd: Mapped[float] = mapped_column(Float)
    stake: Mapped[float] = mapped_column(Float)
    retorno_esperado: Mapped[float] = mapped_column(Float)
    lucro: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[BetStatus] = mapped_column(Enum(BetStatus), default=BetStatus.open)
    data_evento: Mapped[datetime] = mapped_column(DateTime)
    push_token: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
