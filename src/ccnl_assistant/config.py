"""Impostazioni lette dalle variabili d'ambiente o dal file .env."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Impostazioni(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://ccnl:ccnl@localhost:5432/ccnl"
    cartella_dati: Path = Path("data")
