from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./bets.db"
    sofascore_base_url: str = "https://api.sofascore.com/api/v1"
    firebase_credentials_path: str | None = None
    firebase_app_name: str = "bets-tracker"
    scheduler_timezone: str = "America/Sao_Paulo"


settings = Settings()
