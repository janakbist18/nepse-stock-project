from __future__ import annotations

import logging
from datetime import date

import pandas as pd

from ..http import HttpClient
from ..utils.frames import standardize_numeric

logger = logging.getLogger(__name__)

INDEX_HISTORY_URL = "https://www.sharesansar.com/index-history-data"


class IndexHistoryExtractor:
    def __init__(self) -> None:
        self.client = HttpClient()

    def fetch(self, start_date: date | None = None, end_date: date | None = None) -> pd.DataFrame:
        # First, visit the page to establish session/cookies
        self.client.get(INDEX_HISTORY_URL)

        # Prepare AJAX request parameters
        params = {
            "index_id": 12,
            "from": start_date.isoformat() if start_date else "",
            "to": end_date.isoformat() if end_date else "",
            "draw": 1,
            "start": 0,
            "length": 5000,
            "search[value]": "",
            "search[regex]": "false",
            "order[0][column]": 8,
            "order[0][dir]": "desc",
        }

        # Make AJAX request with proper headers
        headers = {
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "X-Requested-With": "XMLHttpRequest",
        }

        response = self.client.get(INDEX_HISTORY_URL, params=params, headers=headers)
        data = response.json()
        rows = data.get("data", [])

        if not rows:
            logger.warning("No index history data returned from API")
            return pd.DataFrame()

        df = pd.DataFrame(rows)

        # Rename columns based on API response structure
        rename_map = {
            "date": "trade_date",
            "open": "open",
            "high": "high",
            "low": "low",
            "close": "close",
            "change_points": "change_points",
            "change_percent": "change_percent",
            "turnover": "turnover",
        }

        # Only rename columns that exist
        existing_renames = {k: v for k, v in rename_map.items() if k in df.columns}
        df = df.rename(columns=existing_renames)

        expected = [
            "trade_date",
            "open",
            "high",
            "low",
            "close",
            "change_points",
            "change_percent",
            "turnover",
        ]
        df = df[[c for c in expected if c in df.columns]].copy()

        # Convert trade_date to date object
        df["trade_date"] = pd.to_datetime(df["trade_date"], errors="coerce").dt.date

        # Standardize numeric columns
        for col in ["open", "high", "low", "close", "change_points", "change_percent", "turnover"]:
            if col in df.columns:
                df[col] = standardize_numeric(df[col])

        df = df.dropna(subset=["trade_date"]).drop_duplicates(subset=["trade_date"]).sort_values("trade_date")
        df["source"] = "sharesansar"

        if start_date:
            df = df[df["trade_date"] >= start_date]
        if end_date:
            df = df[df["trade_date"] <= end_date]

        logger.info("Fetched %s index-history rows", len(df))
        return df.reset_index(drop=True)
