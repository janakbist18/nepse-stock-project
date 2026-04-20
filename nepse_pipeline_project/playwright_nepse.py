from playwright.sync_api import sync_playwright
import pandas as pd
import time
import json
import os

BASE_URL = "https://www.sharesansar.com/index-history-data"
CHECKPOINT_FILE = "fetch_checkpoint.json"


def load_checkpoint():
    """Load progress from checkpoint file"""
    if os.path.exists(CHECKPOINT_FILE):
        try:
            with open(CHECKPOINT_FILE, "r") as f:
                return json.load(f)
        except:
            pass
    return {"fetched_ranges": []}


def save_checkpoint(checkpoint):
    """Save progress to checkpoint file"""
    with open(CHECKPOINT_FILE, "w") as f:
        json.dump(checkpoint, f, indent=2)


def create_new_page(playwright):
    """Create a fresh browser and page context"""
    browser = playwright.chromium.launch(
        headless=False,
        args=["--start-maximized"]
    )
    context = browser.new_context()
    page = context.new_page()
    return browser, context, page

def fetch_month(page, start_date, end_date):
    page.goto(BASE_URL, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(3000)

    # select NEPSE Index
    page.select_option("#index", value="12")
    page.wait_for_timeout(1000)

    # force set From Date
    page.click("#fromDate")
    page.keyboard.press("Control+A")
    page.keyboard.press("Backspace")
    page.type("#fromDate", start_date, delay=50)
    page.press("#fromDate", "Tab")

    # force set To Date
    page.click("#toDate")
    page.keyboard.press("Control+A")
    page.keyboard.press("Backspace")
    page.type("#toDate", end_date, delay=50)
    page.press("#toDate", "Tab")

    page.wait_for_timeout(1000)

    # debug: check if values really changed
    from_val = page.input_value("#fromDate")
    to_val = page.input_value("#toDate")
    print("From set to:", from_val)
    print("To set to:", to_val)

    # click search
    page.click("#btn_indxhis_submit")
    page.wait_for_timeout(5000)

    # set max page length
    page.evaluate("""
    () => {
        const table = $('#myTable').DataTable();
        table.page.len(50).draw();
    }
    """)
    page.wait_for_timeout(3000)

    all_rows = []

    while True:
        rows = page.evaluate("""
        () => {
            const table = $('#myTable').DataTable();
            return table.rows({ page: 'current' }).data().toArray();
        }
        """)

        if rows:
            all_rows.extend(rows)

        info = page.evaluate("""
        () => {
            const table = $('#myTable').DataTable();
            const info = table.page.info();
            return { page: info.page, pages: info.pages };
        }
        """)

        print(f"  Page {info['page'] + 1}/{info['pages']}, rows: {len(rows)}")

        if info["page"] + 1 >= info["pages"]:
            break

        page.evaluate("""
        () => {
            const table = $('#myTable').DataTable();
            table.page('next').draw('page');
        }
        """)
        page.wait_for_timeout(2500)

    return all_rows


def month_ranges(start_year=2016, start_month=12, end_year=2026, end_month=4):
    ranges = []
    for year in range(start_year, end_year + 1):
        first_m = start_month if year == start_year else 1
        last_m = end_month if year == end_year else end_month if year == end_year else 12
        if year != end_year:
            last_m = 12

        for month in range(first_m, last_m + 1):
            start = pd.Timestamp(year=year, month=month, day=1)
            end = start + pd.offsets.MonthEnd(1)
            ranges.append((start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")))
    return ranges


def main():
    all_rows = []
    checkpoint = load_checkpoint()
    fetched_ranges = checkpoint["fetched_ranges"]

    with sync_playwright() as playwright:
        browser = None
        context = None
        page = None

        try:
            for start_date, end_date in month_ranges():
                range_key = f"{start_date}_{end_date}"

                # Skip if already fetched
                if range_key in fetched_ranges:
                    print(f"[SKIP] {start_date} to {end_date} (already fetched)")
                    continue

                print(f"Fetching {start_date} to {end_date} ...")

                # Create new browser/page if needed or if previous failed
                if page is None:
                    print("  Creating new browser instance...")
                    browser, context, page = create_new_page(playwright)

                try:
                    rows = fetch_month(page, start_date, end_date)
                    print(f"  [OK] Total rows for month: {len(rows)}")

                    if rows:
                        all_rows.extend(rows)

                    fetched_ranges.append(range_key)
                    checkpoint["fetched_ranges"] = fetched_ranges
                    save_checkpoint(checkpoint)

                except Exception as e:
                    print(f"  [ERROR] {start_date} to {end_date}: {e}")
                    print(f"  [RESTART] Restarting browser...")

                    # Close browser gracefully
                    try:
                        if browser:
                            browser.close()
                    except:
                        pass

                    # Reset for next iteration
                    browser = None
                    context = None
                    page = None
                    time.sleep(3)

                time.sleep(2)

        finally:
            if browser:
                try:
                    browser.close()
                except:
                    pass

    if all_rows:
        df = pd.DataFrame(all_rows)

        df = df.rename(columns={
            "current": "close",
            "published_date": "date",
            "change_": "change_points",
            "per_change": "change_percent"
        })

        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"], errors="coerce")

        numeric_cols = ["open", "high", "low", "close", "change_points", "change_percent", "turnover"]
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        if "date" in df.columns:
            df = df.drop_duplicates(subset=["date"]).sort_values("date")

        df.to_csv("nepse_daily_2016_12_to_2026_04.csv", index=False)
        print("\n[OK] Saved: nepse_daily_2016_12_to_2026_04.csv")
        print("Total unique trading days:", len(df))
    else:
        print("\n[ERROR] No data collected.")


if __name__ == "__main__":
    main()