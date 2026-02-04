from datetime import date

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from app.db import Base, engine, get_db
from app.jobs.scheduler import BetScheduler
from app.models import Bet, BetStatus
from app.schemas import BetCreate, BetResponse, CalendarDaySummary, CalendarMonthDay
from app.services.calendar_service import get_day_summary, get_month_summary

app = FastAPI(title="Bet Tracker")

scheduler = BetScheduler()


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    scheduler.start()


@app.on_event("shutdown")
def on_shutdown():
    scheduler.shutdown()


@app.post("/bets", response_model=BetResponse)
def create_bet(payload: BetCreate, db: Session = Depends(get_db)):
    retorno_esperado = payload.stake * payload.odd
    bet = Bet(
        casa_aposta=payload.casa_aposta,
        esporte=payload.esporte,
        liga=payload.liga,
        event=payload.event,
        home_team=payload.home_team,
        away_team=payload.away_team,
        market=payload.market,
        odd=payload.odd,
        stake=payload.stake,
        retorno_esperado=retorno_esperado,
        data_evento=payload.data_evento,
        push_token=payload.push_token,
    )
    db.add(bet)
    db.commit()
    db.refresh(bet)
    return bet


@app.get("/bets/{bet_id}", response_model=BetResponse)
def get_bet(bet_id: str, db: Session = Depends(get_db)):
    bet = db.query(Bet).filter(Bet.id == bet_id).first()
    if not bet:
        raise HTTPException(status_code=404, detail="Bet not found")
    return bet


@app.get("/bets", response_model=list[BetResponse])
def list_bets(status: BetStatus | None = None, db: Session = Depends(get_db)):
    query = db.query(Bet)
    if status:
        query = query.filter(Bet.status == status)
    return query.order_by(Bet.data_evento.desc()).all()


@app.get("/calendar/{calendar_date}", response_model=CalendarDaySummary)
def get_calendar_day(calendar_date: date, db: Session = Depends(get_db)):
    summary = get_day_summary(db, calendar_date)
    return summary


@app.get("/calendar/month/{year}/{month}", response_model=list[CalendarMonthDay])
def get_calendar_month(year: int, month: int, db: Session = Depends(get_db)):
    return get_month_summary(db, year, month)
