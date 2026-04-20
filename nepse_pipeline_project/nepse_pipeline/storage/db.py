from __future__ import annotations

from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text


class Database:
    def __init__(self, sqlite_path: Path) -> None:
        sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(f"sqlite:///{sqlite_path}")

    def init(self) -> None:
        statements = [
            """
            CREATE TABLE IF NOT EXISTS index_history (
                trade_date DATE PRIMARY KEY,
                open REAL,
                high REAL,
                low REAL,
                close REAL,
                change_points REAL,
                change_percent REAL,
                turnover REAL,
                source TEXT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS daily_market (
                fetched_at TIMESTAMP,
                symbol TEXT,
                open REAL,
                high REAL,
                low REAL,
                ltp REAL,
                prev_close REAL,
                volume REAL,
                change_points REAL,
                change_percent REAL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS companies (
                symbol TEXT PRIMARY KEY,
                company_name TEXT,
                listed_shares REAL,
                paidup_value REAL,
                total_paidup REAL,
                fetched_at TIMESTAMP
            )
            """,
        ]
        with self.engine.begin() as conn:
            for stmt in statements:
                conn.execute(text(stmt))

    def _table_exists(self, table_name: str) -> bool:
        query = "SELECT name FROM sqlite_master WHERE type='table' AND name=:name"
        with self.engine.begin() as conn:
            result = conn.execute(text(query), {"name": table_name}).fetchone()
        return result is not None

    def upsert_index_history(self, df: pd.DataFrame) -> None:
        if df.empty:
            return
        existing = pd.read_sql("SELECT * FROM index_history", self.engine) if self._table_exists("index_history") else pd.DataFrame()
        combined = pd.concat([existing, df], ignore_index=True)
        combined = combined.drop_duplicates(subset=["trade_date"], keep="last").sort_values("trade_date")
        combined.to_sql("index_history", self.engine, if_exists="replace", index=False)

    def append_daily_market(self, df: pd.DataFrame) -> None:
        if df.empty:
            return
        df.to_sql("daily_market", self.engine, if_exists="append", index=False)

    def upsert_companies(self, df: pd.DataFrame) -> None:
        if df.empty:
            return
        existing = pd.read_sql("SELECT * FROM companies", self.engine) if self._table_exists("companies") else pd.DataFrame()
        combined = pd.concat([existing, df], ignore_index=True)
        combined = combined.drop_duplicates(subset=["symbol"], keep="last").sort_values("symbol")
        combined.to_sql("companies", self.engine, if_exists="replace", index=False)

    def export_table(self, table_name: str, destination: Path) -> None:
        destination.parent.mkdir(parents=True, exist_ok=True)
        df = pd.read_sql(f"SELECT * FROM {table_name}", self.engine)
        df.to_csv(destination, index=False)
