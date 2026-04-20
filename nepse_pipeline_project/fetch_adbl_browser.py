"""
Fetch ADBL (Agricultural Development Bank Limited) - REAL DATA
Using Playwright to fetch actual historical stock data from sharesansar.com
"""

from playwright.sync_api import sync_playwright
import pandas as pd
import time
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ADBLRealFetcher:
    """Fetch real ADBL data using Playwright"""

    def __init__(self):
        self.symbol = 'ADBL'
        self.company_name = 'Agricultural Development Bank Limited'
        self.all_data = []

    def fetch_adbl_real_data(self):
        """
        Fetch real ADBL historical data from sharesansar.com
        using browser automation
        """
        logger.info(f"Starting ADBL real data fetch from sharesansar.com...")

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=False,
                args=["--disable-blink-features=AutomationControlled"]
            )
            context = browser.new_context()
            page = context.new_page()

            try:
                # Navigate to ADBL company page on sharesansar
                # Pattern: https://www.sharesansar.com/company/[symbol]
                url = f"https://www.sharesansar.com/company/{self.symbol}"
                logger.info(f"Loading: {url}")

                page.goto(url, wait_until="networkidle", timeout=60000)
                page.wait_for_load_state("networkidle")
                time.sleep(2)

                logger.info("Page loaded successfully")

                # Look for historical data table
                # Wait for table to appear
                try:
                    page.wait_for_selector("table", timeout=10000)
                    logger.info("Table found on page")
                except:
                    logger.warning("Table selector not found immediately")

                # Set page size if DataTable exists
                try:
                    page.evaluate("""
                    () => {
                        try {
                            const table = $('#myTable').DataTable();
                            table.page.len(100).draw();
                        } catch(e) {
                            console.log('DataTable not found:', e);
                        }
                    }
                    """)
                    logger.info("Page size set to 100")
                except:
                    logger.info("Could not access DataTable")

                time.sleep(2)

                # Collect all rows from all pages
                page_num = 0
                while True:
                    try:
                        # Extract table data from current page
                        rows = page.evaluate("""
                        () => {
                            const rows = [];
                            const table = document.querySelector('table');
                            if (table) {
                                const tbody = table.querySelector('tbody');
                                if (tbody) {
                                    const trs = tbody.querySelectorAll('tr');
                                    trs.forEach(tr => {
                                        const cells = tr.querySelectorAll('td');
                                        if (cells.length > 0) {
                                            const row = [];
                                            cells.forEach(cell => {
                                                row.push(cell.textContent.trim());
                                            });
                                            rows.push(row);
                                        }
                                    });
                                }
                            }
                            return rows;
                        }
                        """)

                        if rows:
                            self.all_data.extend(rows)
                            logger.info(f"Page {page_num + 1}: Extracted {len(rows)} rows")

                        # Try to go to next page using DataTable
                        next_btn = page.query_selector("a.next")
                        if next_btn and not next_btn.is_disabled():
                            logger.info("Moving to next page...")
                            next_btn.click()
                            time.sleep(2)
                            page_num += 1
                        else:
                            logger.info("Reached last page")
                            break

                    except Exception as e:
                        logger.warning(f"Error on page {page_num}: {e}")
                        break

                logger.info(f"✓ Collected {len(self.all_data)} total rows")

            except Exception as e:
                logger.error(f"Error during fetch: {e}")
            finally:
                browser.close()

        return self._process_data()

    def _process_data(self):
        """Process extracted data into DataFrame"""
        if not self.all_data:
            logger.warning("No data extracted")
            return None

        try:
            # Typical sharesansar table structure:
            # [Date, Open, High, Low, Close, Volume, Amount, Change, Change%]
            df = pd.DataFrame(self.all_data)

            # Set column names based on expected structure
            expected_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Amount', 'Change', 'Change%']
            if len(df.columns) >= len(expected_cols):
                df.columns = expected_cols[:len(df.columns)]

            logger.info(f"DataFrame columns: {list(df.columns)}")

            # Clean data
            df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

            # Convert numeric columns
            numeric_cols = ['Open', 'High', 'Low', 'Close', 'Volume', 'Amount', 'Change', 'Change%']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')

            # Remove rows with missing dates
            df = df.dropna(subset=['Date'])

            # Sort by date
            df = df.sort_values('Date').reset_index(drop=True)

            # Add metadata
            df.insert(1, 'Symbol', self.symbol)
            df.insert(2, 'Company', self.company_name)

            logger.info(f"\n=== ADBL Real Data Summary ===")
            logger.info(f"Total Records: {len(df)}")
            if len(df) > 0:
                logger.info(f"Date Range: {df['Date'].min()} to {df['Date'].max()}")
                if 'Close' in df.columns:
                    logger.info(f"Price Range: Rs {df['Close'].min():.2f} - Rs {df['Close'].max():.2f}")
                    logger.info(f"Latest Close: Rs {df['Close'].iloc[-1]:.2f}")
            logger.info("=" * 30)

            return df

        except Exception as e:
            logger.error(f"Error processing data: {e}")
            return None

    def save_to_csv(self, filename='ADBL_20years_daily_REAL.csv'):
        """Save dataframe to CSV"""
        if not hasattr(self, 'df') or self.df is None or len(self.df) == 0:
            logger.error("No dataframe to save")
            return None

        self.df.to_csv(filename, index=False)
        logger.info(f"✓ Saved to: {filename}")
        return filename


def main():
    """Main execution"""
    fetcher = ADBLRealFetcher()

    # Fetch real data
    df = fetcher.fetch_adbl_real_data()
    fetcher.df = df  # Store for saving

    if df is not None and len(df) > 0:
        logger.info("\n✓ Successfully fetched ADBL real data!")
        fetcher.save_to_csv('ADBL_20years_daily_REAL.csv')
    else:
        logger.error("\n✗ Failed to fetch ADBL real data")


if __name__ == "__main__":
    main()
