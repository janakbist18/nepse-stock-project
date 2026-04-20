from playwright.sync_api import sync_playwright
import pandas as pd
import time
import json
import os

BASE_URL = "https://www.sharesansar.com/index-history-data"
CHECKPOINT_FILE = "fetch_checkpoint.json"


def load_checkpoint():
    """Load progress from checkpoint file"""
    default = {"fetched_ranges": [], "failed_ranges": [], "data": []}
    if os.path.exists(CHECKPOINT_FILE):
        try:
            with open(CHECKPOINT_FILE, "r") as f:
                loaded = json.load(f)
                # Merge with defaults to handle old checkpoint files
                return {**default, **loaded}
        except:
            pass
    return default


def save_checkpoint(checkpoint):
    """Save progress to checkpoint file"""
    with open(CHECKPOINT_FILE, "w") as f:
        json.dump(checkpoint, f, indent=2)


def fetch_month_with_new_browser(playwright, start_date, end_date):
    """Fetch month data using a fresh browser instance"""
    browser = None
    try:
        # Create fresh browser for each month
        browser = playwright.chromium.launch(headless=False, args=["--disable-blink-features=AutomationControlled"])
        context = browser.new_context()
        page = context.new_page()

        print(f"  [BROWSER] Fresh instance created")
        page.goto(BASE_URL, wait_until="networkidle", timeout=120000)
        page.wait_for_load_state("networkidle")
        print(f"  [LOAD] Page loaded successfully")
        time.sleep(2)

        # Select NEPSE Index
        index_select = page.query_selector("#index")
        if index_select:
            page.select_option("#index", value="12")
            time.sleep(1)
            print(f"  [SELECT] Index selected")

        # Fill From Date
        from_input = page.query_selector("#fromDate")
        if from_input:
            from_input.fill(start_date)
            time.sleep(0.5)

        # Fill To Date
        to_input = page.query_selector("#toDate")
        if to_input:
            to_input.fill(end_date)
            time.sleep(0.5)

        print(f"  [DATES] {start_date} to {end_date} entered")

        # Click search
        search_btn = page.query_selector("#btn_indxhis_submit")
        if search_btn:
            search_btn.click()
            page.wait_for_timeout(3000)
            print(f"  [SEARCH] Button clicked")

        # Wait for table
        try:
            page.wait_for_selector("#myTable", timeout=30000)
            print(f"  [TABLE] Table appeared")
        except:
            print(f"  [WARN] Table selector not found")

        page.wait_for_timeout(3000)

        # Set page size to 50
        try:
            page.evaluate("""
            () => {
                try {
                    const table = $('#myTable').DataTable();
                    table.page.len(50).draw();
                } catch(e) {
                    console.log('DataTable error:', e);
                }
            }
            """)
            print(f"  [SIZE] Page size set to 50")
        except Exception as e:
            print(f"  [WARN] Could not set page size: {e}")

        page.wait_for_timeout(2000)

        # Collect all rows
        all_rows = []
        page_num = 0

        while True:
            try:
                rows = page.evaluate("""
                () => {
                    try {
                        const table = $('#myTable').DataTable();
                        return table.rows({ page: 'current' }).data().toArray();
                    } catch(e) {
                        console.log('Error getting rows:', e);
                        return [];
                    }
                }
                """)

                if rows:
                    all_rows.extend(rows)
                    print(f"  [PAGE] {page_num + 1} - {len(rows)} rows collected")

                # Check if more pages
                info = page.evaluate("""
                () => {
                    try {
                        const table = $('#myTable').DataTable();
                        const info = table.page.info();
                        return { page: info.page, pages: info.pages };
                    } catch(e) {
                        return { page: 0, pages: 1 };
                    }
                }
                """)

                if info["page"] + 1 >= info["pages"]:
                    print(f"  [DONE] Reached last page ({info['page'] + 1}/{info['pages']})")
                    break

                # Go to next page
                page.evaluate("""
                () => {
                    try {
                        const table = $('#myTable').DataTable();
                        table.page('next').draw('page');
                    } catch(e) {
                        console.log('Error going to next page:', e);
                    }
                }
                """)
                page.wait_for_timeout(2000)
                page_num += 1

            except Exception as e:
                print(f"  [ERROR] While collecting rows: {str(e)[:80]}")
                break

        print(f"  [TOTAL] {len(all_rows)} rows collected for {start_date} to {end_date}")
        return all_rows

    except Exception as e:
        print(f"  [ERROR] Fetch failed: {str(e)[:100]}")
        return []
    finally:
        if browser:
            try:
                browser.close()
                print(f"  [CLOSED] Browser closed")
            except:
                pass


def month_ranges(start_year=2016, start_month=12, end_year=2026, end_month=4):
    """Generate month ranges"""
    ranges = []
    for year in range(start_year, end_year + 1):
        first_m = start_month if year == start_year else 1
        last_m = end_month if year == end_year else 12

        for month in range(first_m, last_m + 1):
            start = pd.Timestamp(year=year, month=month, day=1)
            end = start + pd.offsets.MonthEnd(1)
            ranges.append((start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")))
    return ranges


def main():
    checkpoint = load_checkpoint()
    fetched_ranges = checkpoint["fetched_ranges"]
    failed_ranges = checkpoint.get("failed_ranges", [])
    all_rows = checkpoint.get("data", [])

    with sync_playwright() as playwright:
        count = 0
        for start_date, end_date in month_ranges():
            range_key = f"{start_date}_{end_date}"

            if range_key in fetched_ranges:
                print(f"\n[SKIP] {start_date} to {end_date} (already fetched)")
                continue

            if range_key in failed_ranges:
                print(f"\n[SKIP] {start_date} to {end_date} (previously failed)")
                continue

            print(f"\n[FETCH] {start_date} to {end_date}")
            count += 1

            try:
                rows = fetch_month_with_new_browser(playwright, start_date, end_date)

                if rows:
                    all_rows.extend(rows)
                    checkpoint["data"] = all_rows
                    checkpoint["fetched_ranges"].append(range_key)
                    save_checkpoint(checkpoint)
                    print(f"[SAVED] Checkpoint updated ({len(checkpoint['fetched_ranges'])} months)")
                else:
                    print(f"[WARN] No data for this month - marking as failed")
                    checkpoint["failed_ranges"].append(range_key)
                    save_checkpoint(checkpoint)

            except KeyboardInterrupt:
                print("\n[INTERRUPT] User stopped execution")
                break
            except Exception as e:
                print(f"[ERROR] Month failed: {e}")
                checkpoint["failed_ranges"].append(range_key)
                save_checkpoint(checkpoint)

            time.sleep(1)

        print(f"\n[SUMMARY] Processed {count} new months")
        if failed_ranges:
            print(f"[SUMMARY] {len(failed_ranges)} months previously failed (skipped)")

    # Save final data
    if all_rows:
        df = pd.DataFrame(all_rows)

        # Rename columns
        df = df.rename(columns={
            "current": "close",
            "published_date": "date",
            "change_": "change_points",
            "per_change": "change_percent"
        })

        # Convert types
        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"], errors="coerce")

        numeric_cols = ["open", "high", "low", "close", "change_points", "change_percent", "turnover"]
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # Deduplicate
        if "date" in df.columns:
            df = df.drop_duplicates(subset=["date"]).sort_values("date")

        output_file = "nepse_daily_2016_12_to_2026_04.csv"
        df.to_csv(output_file, index=False)
        print(f"\n[OK] Saved: {output_file}")
        print(f"[STATS] Total unique trading days: {len(df)}")
    else:
        print(f"\n[ERROR] No data collected")


if __name__ == "__main__":
    main()
