from __future__ import annotations

from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.orm import Session

from app.config import settings
from app.db import SessionLocal
from app.models import Bet, BetStatus
from app.services.calendar_service import classify_day, get_day_summary
from app.services.decision_engine import evaluate_bet
from app.services.push_service import PushService
from app.services.sofascore_service import SofaScoreService


class BetScheduler:
    def __init__(self) -> None:
        self.scheduler = BackgroundScheduler(timezone=settings.scheduler_timezone)
        self.sofascore = SofaScoreService()
        self.push_service = PushService()

    def start(self) -> None:
        self.scheduler.add_job(self.update_open_bets, "interval", minutes=5)
        self.scheduler.add_job(
            self.send_daily_summary,
            CronTrigger(hour=23, minute=59, timezone=settings.scheduler_timezone),
        )
        self.scheduler.start()

    def shutdown(self) -> None:
        self.scheduler.shutdown(wait=False)

    def update_open_bets(self) -> None:
        db = SessionLocal()
        try:
            open_bets = db.query(Bet).filter(Bet.status == BetStatus.open).all()
            for bet in open_bets:
                event = self.sofascore.find_event(bet.home_team, bet.away_team)
                if not event:
                    continue
                result = self.sofascore.get_event_result(event["id"])
                if not result:
                    continue
                if result.home_score is None or result.away_score is None:
                    continue
                new_status = evaluate_bet(bet, result.home_score, result.away_score, result.status)
                if new_status == BetStatus.open:
                    continue
                bet.status = new_status
                bet.lucro = _calculate_profit(bet, new_status)
                db.add(bet)
                db.commit()
                if bet.push_token:
                    title = "Aposta finalizada"
                    body = f"{bet.home_team} x {bet.away_team} → {new_status.value}"
                    self.push_service.send_push(bet.push_token, title, body)
        finally:
            db.close()

    def send_daily_summary(self) -> None:
        db = SessionLocal()
        try:
            today = datetime.now().date()
            summary = get_day_summary(db, today)
            if summary["total_bets"] == 0:
                return
            classification = classify_day(summary["lucro"])
            title = "Resumo do dia"
            status_label = _day_label(classification)
            body = f"Resumo do dia: {summary['lucro']:+.2f} | {status_label}"
            tokens = _distinct_tokens(db)
            for token in tokens:
                self.push_service.send_push(token, title, body)
        finally:
            db.close()


def _calculate_profit(bet: Bet, status: BetStatus) -> float:
    if status == BetStatus.win:
        return bet.stake * (bet.odd - 1)
    if status == BetStatus.loss:
        return -bet.stake
    return 0.0


def _distinct_tokens(db: Session) -> list[str]:
    tokens = db.query(Bet.push_token).filter(Bet.push_token.isnot(None)).distinct().all()
    return [token[0] for token in tokens if token[0]]


def _day_label(classification: str) -> str:
    if classification == "GREEN":
        return "🟢 GREEN DAY"
    if classification == "RED":
        return "🔴 RED DAY"
    return "NEUTRAL DAY"
