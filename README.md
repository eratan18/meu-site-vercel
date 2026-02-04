# Bet Tracker Backend

Backend em FastAPI para acompanhamento de apostas esportivas com atualização automática via SofaScore, calendário diário e push notifications.

## Requisitos

- Python 3.11+
- Firebase service account (opcional para push)

## Configuração

Variáveis de ambiente suportadas:

- `DATABASE_URL` (default: `sqlite:///./bets.db`)
- `SOFASCORE_BASE_URL` (default: `https://api.sofascore.com/api/v1`)
- `FIREBASE_CREDENTIALS_PATH` (arquivo JSON do service account)
- `SCHEDULER_TIMEZONE` (default: `America/Sao_Paulo`)

## Executar

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Endpoints principais

- `POST /bets`
- `GET /bets`
- `GET /bets/{bet_id}`
- `GET /calendar/{date}`
- `GET /calendar/month/{year}/{month}`
