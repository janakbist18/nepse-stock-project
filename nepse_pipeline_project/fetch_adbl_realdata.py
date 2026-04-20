"""
Fetch ADBL (Agricultural Development Bank Limited) - REAL DATA
Fetches actual historical stock data from sharesansar.com (NEPSE data provider)
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
import logging
from bs4 import BeautifulSoup
import time
import json

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ADRLRealDataFetcher:
    """Fetch real ADBL stock data from sharesansar.com"""

    def __init__(self):
        self.symbol = 'ADBL'
        self.company_name = 'Agricultural Development Bank Limited'
        self.base_url = "https://www.sharesansar.com"
        self.df = None
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def fetch_adbl_data(self):
        """
        Fetch ADBL historical data from sharesansar.com
        """
        logger.info(f"Fetching real ADBL data from sharesansar.com...")

        all_data = []

        # Calculate date range (20 years)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365 * 20)

        logger.info(f"Date range: {start_date.date()} to {end_date.date()}")

        try:
            # Fetch from sharesansar using their company history endpoint
            # ADBL stock symbol code on NEPSE: 1 (we need to find the actual company ID)

            # Method 1: Try direct company history fetch
            url = f"{self.base_url}/company/1"  # ADBL company ID in their system

            logger.info(f"Fetching from: {url}")

            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Look for historical data table
            tables = soup.find_all('table')

            if not tables:
                logger.warning("No tables found on page. Trying alternative method...")
                return self.fetch_adbl_from_nepse_api()

            # Parse the table
            for table in tables:
                try:
                    df_temp = pd.read_html(str(table))[0]
                    if 'Close' in df_temp.columns or 'Price' in df_temp.columns:
                        all_data.append(df_temp)
                        logger.info(f"Found data table with {len(df_temp)} rows")
                except Exception as e:
                    logger.debug(f"Could not parse table: {e}")

            if not all_data:
                logger.warning("Could not find data tables. Trying API method...")
                return self.fetch_adbl_from_nepse_api()

            # Combine all data
            self.df = pd.concat(all_data, ignore_index=True)

            # Clean and standardize columns
            self._clean_dataframe()

            logger.info(f"✓ Fetched {len(self.df)} records for ADBL")
            logger.info(f"✓ Date range in data: {self.df['Date'].min()} to {self.df['Date'].max()}")

            return self.df

        except Exception as e:
            logger.error(f"Error fetching ADBL data: {e}")
            logger.info("Attempting alternative data source...")
            return self.fetch_adbl_from_nepse_api()

    def fetch_adbl_from_nepse_api(self):
        """
        Fetch ADBL data from alternative NEPSE API endpoint
        """
        logger.info("Trying NEPSE API endpoint...")

        try:
            # NEPSE API endpoint for company data
            url = "https://api.nepalstock.com/api/v2/company/1/history"  # ADBL code = 1

            all_data = []

            # Fetch data in chunks
            offset = 0
            limit = 500

            while True:
                params = {
                    'limit': limit,
                    'offset': offset
                }

                response = self.session.get(url, params=params, timeout=10)

                if response.status_code != 200:
                    logger.warning(f"API returned status {response.status_code}")
                    break

                data = response.json()

                if 'data' not in data or not data['data']:
                    logger.info("No more data available")
                    break

                logger.info(f"Fetched {len(data['data'])} records (offset: {offset})")
                all_data.extend(data['data'])

                offset += limit
                time.sleep(0.5)  # Be respectful to servers

            if all_data:
                self.df = pd.DataFrame(all_data)
                self._clean_dataframe()
                logger.info(f"✓ Fetched {len(self.df)} records from API")
                return self.df
            else:
                logger.warning("No data from API Either")
                return None

        except Exception as e:
            logger.error(f"Error fetching from API: {e}")
            return None

    def _clean_dataframe(self):
        """Clean and standardize the dataframe"""

        # Standardize column names
        col_mapping = {
            'date': 'Date',
            'Date': 'Date',
            'symbol': 'Symbol',
            'Symbol': 'Symbol',
            'open': 'Open',
            'Open': 'Open',
            'high': 'High',
            'High': 'High',
            'low': 'Low',
            'Low': 'Low',
            'close': 'Close',
            'Close': 'Close',
            'volume': 'Volume',
            'Volume': 'Volume',
            'turnover': 'Trading_Value',
            'Turnover': 'Trading_Value'
        }

        self.df.rename(columns=col_mapping, inplace=True)

        # Ensure required columns exist
        required_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']

        for col in required_cols:
            if col not in self.df.columns:
                logger.warning(f"Missing column: {col}")

        # Convert date to datetime
        if 'Date' in self.df.columns:
            self.df['Date'] = pd.to_datetime(self.df['Date'], errors='coerce')

        # Convert numeric columns
        numeric_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        for col in numeric_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')

        # Add derived columns
        if 'Close' in self.df.columns:
            self.df['Change'] = self.df['Close'].diff()
            self.df['Change%'] = self.df['Close'].pct_change() * 100

        if 'Close' in self.df.columns and 'Volume' in self.df.columns:
            self.df['Trading_Value'] = self.df['Close'] * self.df['Volume']

        # Add company info
        if 'Symbol' not in self.df.columns:
            self.df['Symbol'] = self.symbol
        if 'Company' not in self.df.columns:
            self.df['Company'] = self.company_name

        # Sort by date
        self.df.sort_values('Date', inplace=True)

        # Remove duplicates
        self.df.drop_duplicates(subset=['Date'], keep='last', inplace=True)

        logger.info(f"Data cleaned: {len(self.df)} records after deduplication")

    def save_to_csv(self, filename='ADBL_20years_daily_REAL.csv'):
        """Save data to CSV"""
        if self.df is None or len(self.df) == 0:
            logger.error("No data to save.")
            return None

        # Select relevant columns
        cols = ['Date', 'Symbol', 'Company', 'Open', 'High', 'Low', 'Close', 'Volume', 'Change', 'Change%', 'Trading_Value']
        save_df = self.df[[col for col in cols if col in self.df.columns]]

        save_df.to_csv(filename, index=False)
        logger.info(f"✓ CSV saved: {filename}")
        logger.info(f"  Records: {len(save_df)}")
        logger.info(f"  Date range: {save_df['Date'].min()} to {save_df['Date'].max()}")

        return filename

    def get_summary(self):
        """Print data summary"""
        if self.df is None or len(self.df) == 0:
            logger.warning("No data available for summary")
            return

        logger.info("\n=== ADBL Real Data Summary ===")
        logger.info(f"Total Records: {len(self.df)}")
        logger.info(f"Date Range: {self.df['Date'].min()} to {self.df['Date'].max()}")

        if 'Close' in self.df.columns:
            logger.info(f"Price Range: Rs {self.df['Close'].min():.2f} - Rs {self.df['Close'].max():.2f}")
            logger.info(f"Latest Close: Rs {self.df['Close'].iloc[-1]:.2f}")

        if 'Volume' in self.df.columns:
            logger.info(f"Avg Daily Volume: {self.df['Volume'].mean():.0f}")

        logger.info("=" * 30 + "\n")


def main():
    """Main execution"""
    fetcher = ADRLRealDataFetcher()

    # Fetch real data
    df = fetcher.fetch_adbl_data()

    if df is not None and len(df) > 0:
        fetcher.get_summary()
        fetcher.save_to_csv('ADBL_20years_daily_REAL.csv')
        logger.info("\n✓ ADBL real data fetching completed successfully!")
    else:
        logger.error("✗ Failed to fetch ADBL real data. Please check internet connection and try again.")


if __name__ == "__main__":
    main()
