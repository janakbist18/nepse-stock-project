from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class ValidationReport:
    rows: int
    duplicate_dates: int | None = None
    null_key_values: int | None = None
    notes: str = ""


def validate_index_history(df: pd.DataFrame) -> ValidationReport:
    return ValidationReport(
        rows=len(df),
        duplicate_dates=int(df["trade_date"].duplicated().sum()) if "trade_date" in df.columns else None,
        null_key_values=int(df["close"].isna().sum()) if "close" in df.columns else None,
    )


def validate_daily_market(df: pd.DataFrame) -> ValidationReport:
    return ValidationReport(
        rows=len(df),
        null_key_values=int(df["symbol"].isna().sum()) if "symbol" in df.columns else None,
    )


def validate_companies(df: pd.DataFrame) -> ValidationReport:
    return ValidationReport(
        rows=len(df),
        null_key_values=int(df["symbol"].isna().sum()) if "symbol" in df.columns else None,
    )
