"""Application settings, read from the environment or server/.env"""

from datetime import timedelta
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    """The app refuses to start when a required setting is missing or invalid."""

    model_config = SettingsConfigDict(
        env_file=ENV_FILE, extra="ignore", hide_input_in_errors=True
    )

    db_url: str = Field(min_length=1)
    # Logs every SQL query. Useful when debugging, too noisy otherwise.
    db_echo: bool = False
    # HS256 needs a key of at least 32 bytes (RFC 7518, section 3.2).
    jwt_secret: SecretStr = Field(min_length=32)
    jwt_lifetime: timedelta = timedelta(hours=1)


settings = Settings()  # type: ignore[call-arg]  # values come from the environment
