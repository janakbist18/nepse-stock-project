from __future__ import annotations

import argparse
from datetime import date

from .logging_setup import configure_logging
from .pipeline import Pipeline
from .utils.date_utils import parse_iso_date


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="NEPSE data pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("init-db", help="Initialize SQLite database")

    backfill = subparsers.add_parser("backfill-index", help="Fetch index history")
    backfill.add_argument("--start-date", type=parse_iso_date, default=None)
    backfill.add_argument("--end-date", type=parse_iso_date, default=date.today())

    subparsers.add_parser("fetch-daily-market", help="Fetch today's market snapshot")
    subparsers.add_parser("fetch-companies", help="Fetch company master list")
    subparsers.add_parser("export-csv", help="Export tables to CSV")

    return parser


def main() -> None:
    configure_logging()
    parser = build_parser()
    args = parser.parse_args()
    pipeline = Pipeline()

    if args.command == "init-db":
        pipeline.init_db()
    elif args.command == "backfill-index":
        pipeline.backfill_index(start_date=args.start_date, end_date=args.end_date)
    elif args.command == "fetch-daily-market":
        pipeline.fetch_daily_market()
    elif args.command == "fetch-companies":
        pipeline.fetch_companies()
    elif args.command == "export-csv":
        pipeline.export_csv()
    else:
        parser.error("Unknown command")


if __name__ == "__main__":
    main()
