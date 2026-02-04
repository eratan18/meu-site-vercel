from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models import Bet, BetStatus


def classify_day(lucro: float) -> str:
    if lucro > 0:
        return "GREEN"
    if lucro < 0:
        return "RED"
    return "NEUTRAL"


def get_day_summary(db: Session, day: date):
    start = datetime.combine(day, datetime.min.time())
    end = datetime.combine(day, datetime.max.time())
    totals = db.execute(
        select(
            func.count(Bet.id),
            func.sum(case((Bet.status == BetStatus.win, 1), else_=0)),
            func.sum(case((Bet.status == BetStatus.loss, 1), else_=0)),
            func.sum(case((Bet.status == BetStatus.open, 1), else_=0)),
            func.coalesce(func.sum(Bet.lucro), 0.0),
        ).where(Bet.data_evento.between(start, end))
    ).one()

    total_bets, total_win, total_loss, total_open, lucro = totals
    return {
        "date": day.isoformat(),
        "total_bets": int(total_bets or 0),
        "total_win": int(total_win or 0),
        "total_loss": int(total_loss or 0),
        "total_open": int(total_open or 0),
        "lucro": float(lucro or 0.0),
        "classification": classify_day(float(lucro or 0.0)),
    }


def get_month_summary(db: Session, year: int, month: int):
    from calendar import monthrange

    days_in_month = monthrange(year, month)[1]
    results = []
    for day in range(1, days_in_month + 1):
        day_date = date(year, month, day)
        summary = get_day_summary(db, day_date)
        results.append(
            {
                "date": summary["date"],
                "total_bets": summary["total_bets"],
                "lucro": summary["lucro"],
                "classification": summary["classification"],
            }
        )
    return results
