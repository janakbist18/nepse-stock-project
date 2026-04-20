from __future__ import annotations

import json
import logging
from dataclasses import asdict
from datetime import date
from pathlib import Path

from .config import SETTINGS
from .extractors.companies import CompanyListExtractor
from .extractors.daily_market import DailyMarketExtractor
from .extractors.index_history import IndexHistoryExtractor
from .storage.db import Database
from .validators import validate_companies, validate_daily_market, validate_index_history

logger = logging.getLogger(__name__)


class Pipeline:
    def __init__(self) -> None:
        SETTINGS.raw_dir.mkdir(parents=True, exist_ok=True)
        SETTINGS.processed_dir.mkdir(parents=True, exist_ok=True)
        self.db = Database(SETTINGS.sqlite_path)
        self.index_extractor = IndexHistoryExtractor()
        self.daily_extractor = DailyMarketExtractor()
        self.company_extractor = CompanyListExtractor()

    def init_db(self) -> None:
        self.db.init()
        logger.info("Database initialized at %s", SETTINGS.sqlite_path)

    def backfill_index(self, start_date: date | None = None, end_date: date | None = None) -> None:
        df = self.index_extractor.fetch(start_date=start_date, end_date=end_date)
        report = validate_index_history(df)
        self._write_report("index_history_validation.json", asdict(report))
        self.db.upsert_index_history(df)
        logger.info("Index history loaded")

    def fetch_daily_market(self) -> None:
        df = self.daily_extractor.fetch()
        report = validate_daily_market(df)
        self._write_report("daily_market_validation.json", asdict(report))
        self.db.append_daily_market(df)
        logger.info("Daily market loaded")

    def fetch_companies(self) -> None:
        df = self.company_extractor.fetch()
        report = validate_companies(df)
        self._write_report("companies_validation.json", asdict(report))
        self.db.upsert_companies(df)
        logger.info("Companies loaded")

    def export_csv(self) -> None:
        self.db.export_table("index_history", SETTINGS.processed_dir / "index_history.csv")
        self.db.export_table("daily_market", SETTINGS.processed_dir / "daily_market.csv")
        self.db.export_table("companies", SETTINGS.processed_dir / "companies.csv")
        logger.info("CSV export complete")

    def _write_report(self, filename: str, payload: dict) -> None:
        out_path = SETTINGS.processed_dir / filename
        out_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
