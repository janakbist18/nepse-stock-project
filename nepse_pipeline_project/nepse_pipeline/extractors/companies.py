from __future__ import annotations

import logging
from datetime import datetime

import pandas as pd

from ..http import HttpClient
from ..utils.frames import standardize_numeric

logger = logging.getLogger(__name__)

COMPANY_LIST_URL = "https://www.merolagani.com/CompanyList.aspx"


class CompanyListExtractor:
    def __init__(self) -> None:
        self.client = HttpClient()

    def fetch(self) -> pd.DataFrame:
        response = self.client.get(COMPANY_LIST_URL)
        tables = pd.read_html(response.text)
        if not tables:
            raise ValueError("No company list tables found")

        cleaned_frames: list[pd.DataFrame] = []
        for table in tables:
            cols = [str(c).strip().lower().replace(" ", "_") for c in table.columns]
            table = table.copy()
            table.columns = cols
            if {"symbol", "company_name"}.issubset(set(cols)):
                cleaned_frames.append(table)

        if not cleaned_frames:
            raise ValueError("No recognizable company list tables found")

        df = pd.concat(cleaned_frames, ignore_index=True)
        df = df.rename(
            columns={
                "symbol": "symbol",
                "company_name": "company_name",
                "listed_shares": "listed_shares",
                "paidup_value": "paidup_value",
                "total_paidup": "total_paidup",
            }
        )
        for col in ["listed_shares", "paidup_value", "total_paidup"]:
            if col in df.columns:
                df[col] = standardize_numeric(df[col])

        df["symbol"] = df["symbol"].astype(str).str.strip().str.upper()
        df["company_name"] = df["company_name"].astype(str).str.strip()
        df["fetched_at"] = datetime.utcnow()
        df = df.drop_duplicates(subset=["symbol"]).reset_index(drop=True)

        logger.info("Fetched %s companies", len(df))
        return df
