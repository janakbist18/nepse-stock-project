from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    user_agent: str = os.getenv(
        "USER_AGENT",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    )
    request_timeout: int = int(os.getenv("REQUEST_TIMEOUT", "30"))
    data_dir: Path = Path(os.getenv("DATA_DIR", "data"))
    log_dir: Path = Path(os.getenv("LOG_DIR", "logs"))
    sqlite_path: Path = Path(os.getenv("SQLITE_PATH", "data/processed/nepse.db"))

    @property
    def raw_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def processed_dir(self) -> Path:
        return self.data_dir / "processed"


SETTINGS = Settings()
