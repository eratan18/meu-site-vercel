from __future__ import annotations

from app.models import Bet, BetStatus


def _parse_threshold(market: str) -> float | None:
    parts = market.replace(",", ".").split()
    for part in parts:
        try:
            return float(part)
        except ValueError:
            continue
    return None


def evaluate_bet(bet: Bet, home_score: int, away_score: int, status_type: str) -> BetStatus:
    status_lower = status_type.lower()
    if status_lower in {"canceled", "postponed", "interrupted"}:
        return BetStatus.void
    if status_lower not in {"finished", "afterextra", "afterextratime", "afterpenalties"}:
        return BetStatus.open

    total_goals = home_score + away_score
    market_lower = bet.market.lower()

    if "over" in market_lower:
        threshold = _parse_threshold(market_lower)
        if threshold is None:
            return BetStatus.open
        return BetStatus.win if total_goals > threshold else BetStatus.loss

    if "under" in market_lower:
        threshold = _parse_threshold(market_lower)
        if threshold is None:
            return BetStatus.open
        return BetStatus.win if total_goals < threshold else BetStatus.loss

    if "ambas" in market_lower or "both" in market_lower:
        yes = "sim" in market_lower or "yes" in market_lower
        scored_both = home_score > 0 and away_score > 0
        if yes:
            return BetStatus.win if scored_both else BetStatus.loss
        return BetStatus.win if not scored_both else BetStatus.loss

    if "moneyline" in market_lower or "1x2" in market_lower or "ml" in market_lower:
        if home_score > away_score:
            return BetStatus.win if _is_home_selection(bet, market_lower) else BetStatus.loss
        if away_score > home_score:
            return BetStatus.win if _is_away_selection(bet, market_lower) else BetStatus.loss
        return BetStatus.loss

    if "casa" in market_lower or "home" in market_lower or bet.home_team.lower() in market_lower:
        return BetStatus.win if home_score > away_score else BetStatus.loss
    if "fora" in market_lower or "away" in market_lower or bet.away_team.lower() in market_lower:
        return BetStatus.win if away_score > home_score else BetStatus.loss

    return BetStatus.open


def _is_home_selection(bet: Bet, market_lower: str) -> bool:
    if "home" in market_lower or "casa" in market_lower or "mandante" in market_lower:
        return True
    return bet.home_team.lower() in market_lower


def _is_away_selection(bet: Bet, market_lower: str) -> bool:
    if "away" in market_lower or "fora" in market_lower or "visitante" in market_lower:
        return True
    return bet.away_team.lower() in market_lower
