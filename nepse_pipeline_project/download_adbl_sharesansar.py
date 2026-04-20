"""
Download ADBL Real Data from ShareSansar.com
https://www.sharesansar.com/company/ADBL
"""

from playwright.sync_api import sync_playwright
import pandas as pd
import time
import logging
from datetime import datetime
import json

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ShareSansarADBLDownloader:
    """Download ADBL real data from ShareSansar"""

    def __init__(self):
        self.url = "https://www.sharesansar.com/company/ADBL"
        self.symbol = 'ADBL'
        self.company_name = 'Agricultural Development Bank Limited'
        self.data = []

    def download_adbl_data(self):
        """
        Download ADBL real data from ShareSansar
        Steps:
        1. Open https://www.sharesansar.com/company/ADBL
        2. Navigate to Historical Data tab
        3. Extract all rows from the table
        4. Process pagination if exists
        """
        logger.info("="*70)
        logger.info("Downloading ADBL Real Data from ShareSansar.com")
        logger.info(f"URL: {self.url}")
        logger.info("="*70)

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=False,  # Show browser for debugging
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--disable-extensions",
                ]
            )

            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            page = context.new_page()

            try:
                # Step 1: Navigate to ADBL company page
                logger.info(f"\n[STEP 1] Loading {self.url}")
                page.goto(self.url, wait_until="networkidle", timeout=60000)
                page.wait_for_load_state("networkidle")
                time.sleep(3)
                logger.info("✓ Page loaded successfully")

                # Step 2: Look for Historical Data section
                logger.info("\n[STEP 2] Looking for Historical Data table...")

                # Try to find and click "Historical Data" tab if it exists
                try:
                    hist_tab = page.query_selector("a:has-text('Historical Data')")
                    if hist_tab:
                        hist_tab.click()
                        time.sleep(2)
                        logger.info("✓ Clicked Historical Data tab")
                except:
                    logger.info("No separate Historical Data tab found")

                # Step 3: Wait for table and extract data
                logger.info("\n[STEP 3] Extracting historical data table...")

                try:
                    # Wait for table to appear
                    page.wait_for_selector("table", timeout=15000)
                    logger.info("✓ Table found on page")
                except:
                    logger.warning("⚠ Table not found with default selector")

                time.sleep(2)

                # Step 4: Extract all table rows
                logger.info("\n[STEP 4] Extracting all rows from table...")

                all_rows = []
                page_count = 0

                while True:
                    # Extract current page rows
                    rows_data = page.evaluate("""
                    () => {
                        const rows = [];

                        // Try different table selectors
                        let tables = [
                            document.querySelector('table'),
                            document.querySelector('[class*="table"]'),
                        ];

                        for (let table of tables) {
                            if (!table) continue;

                            const tbody = table.querySelector('tbody');
                            if (!tbody) continue;

                            const trs = tbody.querySelectorAll('tr');
                            trs.forEach(tr => {
                                const cells = tr.querySelectorAll('td');
                                if (cells.length > 0) {
                                    const rowData = [];
                                    cells.forEach(cell => {
                                        rowData.push(cell.textContent.trim());
                                    });
                                    rows.push(rowData);
                                }
                            });

                            if (rows.length > 0) break;
                        }

                        return rows;
                    }
                    """)

                    if rows_data:
                        all_rows.extend(rows_data)
                        page_count += 1
                        logger.info(f"  Page {page_count}: Extracted {len(rows_data)} rows (Total: {len(all_rows)})")
                    else:
                        logger.info(f"  No rows found on page {page_count + 1}")

                    # Step 5: Check for next page button
                    logger.info(f"\n[STEP 5] Checking for next page...")

                    # Try various pagination selectors
                    next_button = None
                    pagination_selectors = [
                        'a.next:not(.disabled)',
                        'button:has-text("Next")',
                        '[rel="next"]',
                        'a[aria-label*="next"]',
                        'li.next a',
                    ]

                    for selector in pagination_selectors:
                        try:
                            next_button = page.query_selector(selector)
                            if next_button:
                                break
                        except:
                            continue

                    if next_button and not next_button.is_disabled():
                        logger.info(f"  ✓ Found next page button")
                        next_button.click()
                        time.sleep(2)
                    else:
                        logger.info(f"  ✗ No more pages (reached last page)")
                        break

                logger.info(f"\n✓ Total rows extracted: {len(all_rows)}")

                # Step 6: Process data into DataFrame
                if all_rows:
                    self._process_to_dataframe(all_rows)
                else:
                    logger.warning("No data extracted from table")

            except Exception as e:
                logger.error(f"Error during download: {e}")
                import traceback
                traceback.print_exc()
            finally:
                browser.close()

        return self.data

    def _process_to_dataframe(self, rows_data):
        """
        Convert extracted rows to DataFrame
        ShareSansar table columns typically:
        Date, Open, High, Low, Close, Volume, Amount, Change, Change%
        """
        logger.info("\n[STEP 6] Processing data into DataFrame...")

        try:
            # Infer column names from first row if available
            # Common ShareSansar column patterns
            column_names = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Amount', 'Change', 'Change%']

            # If rows have different number of columns, adjust
            if rows_data and len(rows_data[0]) < len(column_names):
                column_names = column_names[:len(rows_data[0])]

            # Create DataFrame
            df = pd.DataFrame(rows_data, columns=column_names)

            # Clean data
            logger.info("  Cleaning data...")

            # Convert Date to datetime
            if 'Date' in df.columns:
                df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

            # Convert numeric columns
            numeric_cols = ['Open', 'High', 'Low', 'Close', 'Volume', 'Amount', 'Change', 'Change%']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')

            # Remove rows with missing critical data
            df = df.dropna(subset=['Date', 'Close'], how='any')

            # Sort by date
            df = df.sort_values('Date').reset_index(drop=True)

            # Add metadata columns if not present
            if 'Symbol' not in df.columns:
                df.insert(1, 'Symbol', self.symbol)
            if 'Company' not in df.columns:
                df.insert(2, 'Company', self.company_name)

            self.df = df

            # Print summary
            logger.info(f"\n✓ DataFrame created: {len(df)} records")
            logger.info(f"  Columns: {list(df.columns)}")
            if len(df) > 0:
                logger.info(f"  Date Range: {df['Date'].min()} to {df['Date'].max()}")
                if 'Close' in df.columns:
                    logger.info(f"  Price Range: Rs {df['Close'].min():.2f} - Rs {df['Close'].max():.2f}")
                    logger.info(f"  Latest: Rs {df['Close'].iloc[-1]:.2f}")

        except Exception as e:
            logger.error(f"Error processing data: {e}")

    def save_to_csv(self, filename='ADBL_20years_daily_REAL_sharesansar.csv'):
        """Save downloaded data to CSV"""
        if not hasattr(self, 'df') or self.df is None or len(self.df) == 0:
            logger.error("No data to save")
            return None

        self.df.to_csv(filename, index=False)
        logger.info(f"\n✓ Saved to: {filename}")
        logger.info(f"  Size: {len(self.df)} records")

        return filename

    def save_to_json(self, filename='ADBL_20years_daily_metadata.json'):
        """Save metadata to JSON"""
        if not hasattr(self, 'df') or self.df is None:
            return None

        metadata = {
            'symbol': self.symbol,
            'company': self.company_name,
            'source': 'https://www.sharesansar.com/company/ADBL',
            'download_date': datetime.now().isoformat(),
            'total_records': len(self.df),
            'date_range': {
                'start': str(self.df['Date'].min()),
                'end': str(self.df['Date'].max()),
            },
            'columns': list(self.df.columns),
        }

        if 'Close' in self.df.columns:
            metadata['price_range'] = {
                'min': float(self.df['Close'].min()),
                'max': float(self.df['Close'].max()),
                'latest': float(self.df['Close'].iloc[-1]),
            }

        with open(filename, 'w') as f:
            json.dump(metadata, f, indent=2)

        logger.info(f"✓ Metadata saved to: {filename}")

        return filename


def main():
    """Main execution"""
    downloader = ShareSansarADBLDownloader()

    # Download data
    data = downloader.download_adbl_data()

    if hasattr(downloader, 'df') and downloader.df is not None and len(downloader.df) > 0:
        logger.info("\n" + "="*70)
        logger.info("DOWNLOAD SUCCESSFUL!")
        logger.info("="*70)

        downloader.save_to_csv('ADBL_sharesansar_real_data.csv')
        downloader.save_to_json('ADBL_download_metadata.json')

        logger.info("\n✓ Real ADBL data downloaded successfully!")
        return 0
    else:
        logger.error("\n✗ Failed to download ADBL data")
        logger.info("\nManual Download Instructions:")
        logger.info("1. Open: https://www.sharesansar.com/company/ADBL")
        logger.info("2. Navigate to Historical Data section")
        logger.info("3. Look for Export/Download button (usually near the table)")
        logger.info("4. Select CSV or Excel format")
        logger.info("5. Click Download")
        return 1


if __name__ == "__main__":
    exit(main())
