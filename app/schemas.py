from datetime import datetime

from pydantic import BaseModel, Field

from app.models import BetStatus


class BetCreate(BaseModel):
    casa_aposta: str
    esporte: str
    liga: str
    event: str
    home_team: str
    away_team: str
    market: str
    odd: float
    stake: float
    data_evento: datetime
    push_token: str | None = None


class BetResponse(BaseModel):
    id: str
    casa_aposta: str
    esporte: str
    liga: str
    event: str
    home_team: str
    away_team: str
    market: str
    odd: float
    stake: float
    retorno_esperado: float
    lucro: float
    status: BetStatus
    data_evento: datetime
    push_token: str | None

    class Config:
        from_attributes = True


class CalendarDaySummary(BaseModel):
    date: str = Field(..., description="YYYY-MM-DD")
    total_bets: int
    total_win: int
    total_loss: int
    total_open: int
    lucro: float
    classification: str


class CalendarMonthDay(BaseModel):
    date: str
    total_bets: int
    lucro: float
    classification: str
