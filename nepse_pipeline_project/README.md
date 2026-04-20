# NEPSE Data Pipeline

Production-oriented Python project for collecting and maintaining NEPSE market datasets.

## What this project does

- Collects **NEPSE index history** from public web pages.
- Collects **daily market snapshots / today's share price** from public pages.
- Collects **listed company master data**.
- Normalizes, validates, deduplicates, and stores data.
- Supports CSV and SQLite outputs out of the box.
- Provides a CLI for backfill and daily updates.
- Includes logging, retries, basic tests, and `.env` configuration.

## Important note

This project is production-ready as an engineering skeleton and works with currently visible public pages, but **public 10-year symbol-wise historical OHLCV for every stock is not consistently exposed through one official free endpoint**. For large-scale/commercial use, prefer a **licensed market-data provider**.

## Sources used by default

- ShareSansar index history
- ShareSansar today's share price page
- MeroLagani company list page

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python -m nepse_pipeline.cli init-db
python -m nepse_pipeline.cli backfill-index --start-date 2016-01-01 --end-date 2026-04-06
python -m nepse_pipeline.cli fetch-daily-market
python -m nepse_pipeline.cli fetch-companies
```

## Outputs

- `data/processed/nepse.db`
- `data/processed/index_history.csv`
- `data/processed/daily_market.csv`
- `data/processed/companies.csv`
- logs in `logs/`

## Commands

```bash
python -m nepse_pipeline.cli init-db
python -m nepse_pipeline.cli backfill-index --start-date 2016-01-01 --end-date 2026-04-06
python -m nepse_pipeline.cli fetch-daily-market
python -m nepse_pipeline.cli fetch-companies
python -m nepse_pipeline.cli export-csv
```

## Scheduling

Use Windows Task Scheduler / cron to run daily after market close:

```bash
python -m nepse_pipeline.cli fetch-daily-market
python -m nepse_pipeline.cli backfill-index --start-date 2026-01-01 --end-date 2026-04-06
```

## Future extensions

- Add paid/licensed API adapter
- Add symbol-wise historical backfill adapter
- Add PostgreSQL storage
- Add Airflow / Prefect orchestration
- Add alerting and data quality dashboards
