from __future__ import annotations

import logging
from datetime import datetime

import pandas as pd

from ..http import HttpClient
from ..utils.frames import standardize_numeric

logger = logging.getLogger(__name__)

TODAY_SHARE_PRICE_URL = "https://www.sharesansar.com/today-share-price"


class DailyMarketExtractor:
    def __init__(self) -> None:
        self.client = HttpClient()

    def fetch(self) -> pd.DataFrame:
        response = self.client.get(TODAY_SHARE_PRICE_URL)
        tables = pd.read_html(response.text)
        if not tables:
            raise ValueError("No daily market table found")

        df = tables[0].copy()
        df.columns = [str(c).strip().lower().replace(" ", "_").replace(".", "") for c in df.columns]

        rename_candidates = {
            "symbol": "symbol",
            "open": "open",
            "high": "high",
            "low": "low",
            "ltp": "ltp",
            "prev_closing": "prev_close",
            "volume": "volume",
            "pts_change": "change_points",
            "%_change": "change_percent",
        }
        actual_map = {c: rename_candidates[c] for c in df.columns if c in rename_candidates}
        df = df.rename(columns=actual_map)
        df["fetched_at"] = datetime.utcnow()

        numeric_columns = [
            c for c in ["open", "high", "low", "ltp", "prev_close", "volume", "change_points", "change_percent"] if c in df.columns
        ]
        for col in numeric_columns:
            df[col] = standardize_numeric(df[col])

        if "symbol" in df.columns:
            df["symbol"] = df["symbol"].astype(str).str.strip().str.upper()
            df = df[df["symbol"].str.match(r"^[A-Z0-9]+$")]

        logger.info("Fetched %s daily-market rows", len(df))
        return df.reset_index(drop=True)
