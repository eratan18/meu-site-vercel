from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests

from app.config import settings


@dataclass
class EventResult:
    status: str
    home_score: int | None
    away_score: int | None


class SofaScoreService:
    def __init__(self, base_url: str | None = None, timeout: int = 10) -> None:
        self.base_url = base_url or settings.sofascore_base_url
        self.timeout = timeout

    def find_event(self, home_team: str, away_team: str) -> dict[str, Any] | None:
        query = f"{home_team} {away_team}"
        response = requests.get(
            f"{self.base_url}/search/multi",
            params={"query": query},
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        events = payload.get("events", [])
        home_lower = home_team.lower()
        away_lower = away_team.lower()
        for event in events:
            name = event.get("name", "").lower()
            if home_lower in name and away_lower in name:
                return event
        return None

    def get_event_result(self, event_id: int) -> EventResult | None:
        response = requests.get(f"{self.base_url}/event/{event_id}", timeout=self.timeout)
        response.raise_for_status()
        payload = response.json()
        event = payload.get("event")
        if not event:
            return None
        status_type = event.get("status", {}).get("type")
        if not status_type:
            return None
        home_score = event.get("homeScore", {}).get("current")
        away_score = event.get("awayScore", {}).get("current")
        return EventResult(status=status_type, home_score=home_score, away_score=away_score)
