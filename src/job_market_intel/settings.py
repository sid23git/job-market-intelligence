from __future__ import annotations

import os
from dataclasses import dataclass


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class Settings:
    app_env: str = "local"
    demo_data_size: int = 10000
    database_url: str = "postgresql+psycopg://jobintel:jobintel@localhost:5432/jobintel"
    use_database: bool = False


def get_settings() -> Settings:
    return Settings(
        app_env=os.getenv("APP_ENV", "local"),
        demo_data_size=int(os.getenv("DEMO_DATA_SIZE", "10000")),
        database_url=os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://jobintel:jobintel@localhost:5432/jobintel",
        ),
        use_database=_as_bool(os.getenv("USE_DATABASE"), default=False),
    )

