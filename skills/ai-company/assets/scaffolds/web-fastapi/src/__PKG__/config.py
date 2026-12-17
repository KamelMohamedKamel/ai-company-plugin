from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    environment: str = "development"
    database_path: Path = Path("data/app.sqlite3")
    allowed_origins: tuple[str, ...] = ()

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @classmethod
    def from_env(cls) -> Settings:
        origins = os.environ.get("ALLOWED_ORIGINS", "")
        return cls(
            environment=os.environ.get("APP_ENV", "development"),
            database_path=Path(os.environ.get("DATABASE_PATH", "data/app.sqlite3")),
            allowed_origins=tuple(o.strip() for o in origins.split(",") if o.strip()),
        )
