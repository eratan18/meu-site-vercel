from __future__ import annotations

import logging
from pathlib import Path

import firebase_admin
from firebase_admin import credentials, messaging

from app.config import settings

logger = logging.getLogger(__name__)


class PushService:
    def __init__(self) -> None:
        self.app = self._init_app()

    def _init_app(self):
        if not settings.firebase_credentials_path:
            logger.warning("Firebase credentials path not configured; push notifications disabled.")
            return None
        cred_path = Path(settings.firebase_credentials_path)
        if not cred_path.exists():
            logger.warning("Firebase credentials file not found; push notifications disabled.")
            return None
        try:
            cred = credentials.Certificate(str(cred_path))
            return firebase_admin.initialize_app(cred, name=settings.firebase_app_name)
        except ValueError:
            return firebase_admin.get_app(settings.firebase_app_name)

    def send_push(self, token: str, title: str, body: str) -> None:
        if not self.app:
            logger.info("Skipping push because Firebase is not initialized.")
            return
        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            token=token,
        )
        messaging.send(message, app=self.app)
