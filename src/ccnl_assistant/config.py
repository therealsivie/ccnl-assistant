"""Impostazioni lette dalle variabili d'ambiente o dal file .env."""

from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Impostazioni(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    database_url: str = "postgresql://ccnl:ccnl@localhost:5432/ccnl"
    cartella_dati: Path = Path("data")

    llm_provider: Literal["anthropic", "openai"] = "anthropic"  # "openai" = qualsiasi API compatibile
    llm_modello: str = "claude-haiku-5-5"
    llm_api_key: SecretStr | None = None
    llm_base_url: str | None = None
