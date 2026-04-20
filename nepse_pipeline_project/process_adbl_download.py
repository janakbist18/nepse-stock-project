"""
Process downloaded ADBL data from ShareSansar or other sources
Cleans and standardizes the data format
"""

import pandas as pd
import logging
import os
import sys
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ADBLDataProcessor:
    """Process downloaded ADBL data"""

    def __init__(self):
        self.df = None
        self.symbol = 'ADBL'
        self.company = 'Agricultural Development Bank Limited'

    def load_data(self, filepath):
        """Load data from CSV or Excel"""
        if not os.path.exists(filepath):
            logger.error(f"File not found: {filepath}")
            return False

        logger.info(f"Loading data from: {filepath}")

        try:
            if filepath.endswith('.csv'):
                self.df = pd.read_csv(filepath)
            elif filepath.endswith(('.xlsx', '.xls')):
                self.df = pd.read_excel(filepath)
            else:
                logger.error("Unsupported file format (use .csv or .xlsx)")
                return False

            logger.info(f"✓ Loaded {len(self.df)} records")
            return True

        except Exception as e:
            logger.error(f"Error loading file: {e}")
            return False

    def clean_data(self):
        """Clean and standardize data"""
        if self.df is None:
            logger.error("No data loaded")
            return False

        logger.info("\nCleaning data...")

        try:
            # Step 1: Standardize column names
            logger.info("  • Standardizing column names...")

            col_mapping = {
                'date': 'Date', 'DATE': 'Date', 'Date': 'Date',
                'open': 'Open', 'OPEN': 'Open', 'Open': 'Open',
                'high': 'High', 'HIGH': 'High', 'High': 'High',
                'low': 'Low', 'LOW': 'Low', 'Low': 'Low',
                'close': 'Close', 'CLOSE': 'Close', 'Close': 'Close', 'price': 'Close',
                'volume': 'Volume', 'VOLUME': 'Volume', 'Volume': 'Volume',
                'amount': 'Trading_Value', 'Amount': 'Trading_Value', 'turnover': 'Trading_Value',
                'change': 'Change', 'Change': 'Change',
                'change%': 'Change%', 'Change%': 'Change%', 'change_pct': 'Change%',
            }

            self.df.rename(columns=col_mapping, inplace=True)
            logger.info(f"    Columns: {list(self.df.columns)}")

            # Step 2: Convert Date to datetime
            logger.info("  • Converting dates...")
            if 'Date' in self.df.columns:
                self.df['Date'] = pd.to_datetime(self.df['Date'], errors='coerce')

            # Step 3: Convert numeric columns
            logger.info("  • Converting numeric columns...")
            numeric_cols = ['Open', 'High', 'Low', 'Close', 'Volume', 'Trading_Value', 'Change', 'Change%']
            for col in numeric_cols:
                if col in self.df.columns:
                    # Remove currency symbols and commas
                    if isinstance(self.df[col].iloc[0], str):
                        self.df[col] = self.df[col].str.replace('Rs', '').str.replace(',', '').str.strip()
                    self.df[col] = pd.to_numeric(self.df[col], errors='coerce')

            # Step 4: Remove rows with missing critical data
            logger.info("  • Removing rows with missing critical data...")
            initial_count = len(self.df)
            self.df = self.df.dropna(subset=['Date', 'Close'], how='any')
            removed = initial_count - len(self.df)
            if removed > 0:
                logger.info(f"    Removed {removed} incomplete rows")

            # Step 5: Sort by date
            logger.info("  • Sorting by date...")
            self.df = self.df.sort_values('Date').reset_index(drop=True)

            # Step 6: Remove duplicates
            logger.info("  • Removing duplicates...")
            initial_count = len(self.df)
            self.df = self.df.drop_duplicates(subset=['Date'], keep='last').reset_index(drop=True)
            removed = initial_count - len(self.df)
            if removed > 0:
                logger.info(f"    Removed {removed} duplicate dates")

            # Step 7: Add metadata columns
            logger.info("  • Adding metadata columns...")
            if 'Symbol' not in self.df.columns:
                self.df.insert(1, 'Symbol', self.symbol)
            if 'Company' not in self.df.columns:
                self.df.insert(2, 'Company', self.company)

            # Step 8: Calculate missing metrics
            logger.info("  • Calculating metrics...")
            if 'Change' not in self.df.columns and 'Close' in self.df.columns:
                self.df['Change'] = self.df['Close'].diff()
            if 'Change%' not in self.df.columns and 'Close' in self.df.columns:
                self.df['Change%'] = self.df['Close'].pct_change() * 100
            if 'Trading_Value' not in self.df.columns and 'Close' in self.df.columns and 'Volume' in self.df.columns:
                self.df['Trading_Value'] = self.df['Close'] * self.df['Volume']

            # Step 9: Reorder columns for consistency
            desired_cols = ['Date', 'Symbol', 'Company', 'Open', 'High', 'Low', 'Close',
                          'Volume', 'Change', 'Change%', 'Trading_Value']
            available_cols = [col for col in desired_cols if col in self.df.columns]
            remaining_cols = [col for col in self.df.columns if col not in available_cols]
            self.df = self.df[available_cols + remaining_cols]

            logger.info(f"\n✓ Data cleaned successfully!")
            logger.info(f"  Total records: {len(self.df)}")

            return True

        except Exception as e:
            logger.error(f"Error cleaning data: {e}")
            import traceback
            traceback.print_exc()
            return False

    def validate_data(self):
        """Validate data quality"""
        if self.df is None or len(self.df) == 0:
            logger.error("No data to validate")
            return False

        logger.info("\nValidating data quality...")

        # Check 1: Date range
        if 'Date' in self.df.columns:
            logger.info(f"  • Date Range: {self.df['Date'].min()} to {self.df['Date'].max()}")

        # Check 2: Missing values
        missing = self.df[['Date', 'Close']].isnull().sum()
        logger.info(f"  • Missing values: {missing.sum()} in key columns")

        # Check 3: Price range
        if 'Close' in self.df.columns:
            logger.info(f"  • Close Price Range: Rs {self.df['Close'].min():.2f} - Rs {self.df['Close'].max():.2f}")
            logger.info(f"  • Latest Close: Rs {self.df['Close'].iloc[-1]:.2f}")

        # Check 4: Volume
        if 'Volume' in self.df.columns:
            logger.info(f"  • Avg Daily Volume: {self.df['Volume'].mean():.0f} shares")

        logger.info("\n✓ Data validation complete!")

        return True

    def save_cleaned_data(self, output_path='ADBL_20years_daily_cleaned.csv'):
        """Save cleaned data to CSV"""
        if self.df is None or len(self.df) == 0:
            logger.error("No data to save")
            return None

        try:
            self.df.to_csv(output_path, index=False)
            logger.info(f"\n✓ Saved to: {output_path}")
            logger.info(f"  Records: {len(self.df)}")
            logger.info(f"  Size: {os.path.getsize(output_path) / 1024:.1f} KB")
            return output_path
        except Exception as e:
            logger.error(f"Error saving file: {e}")
            return None

    def print_summary(self):
        """Print data summary"""
        if self.df is None or len(self.df) == 0:
            logger.warning("No data to summarize")
            return

        logger.info("\n" + "="*70)
        logger.info("ADBL DATA SUMMARY")
        logger.info("="*70)
        logger.info(f"Symbol: {self.symbol}")
        logger.info(f"Company: {self.company}")
        logger.info(f"\nRecords: {len(self.df):,}")

        if 'Date' in self.df.columns:
            logger.info(f"Date Range: {self.df['Date'].min().date()} to {self.df['Date'].max().date()}")
            days_covered = (self.df['Date'].max() - self.df['Date'].min()).days
            logger.info(f"Days Covered: {days_covered} ({days_covered/365:.1f} years)")

        if 'Close' in self.df.columns:
            logger.info(f"\nPrice Statistics:")
            logger.info(f"  Min: Rs {self.df['Close'].min():.2f}")
            logger.info(f"  Max: Rs {self.df['Close'].max():.2f}")
            logger.info(f"  Mean: Rs {self.df['Close'].mean():.2f}")
            logger.info(f"  Latest: Rs {self.df['Close'].iloc[-1]:.2f}")

            if len(self.df) > 1:
                change = self.df['Close'].iloc[-1] - self.df['Close'].iloc[0]
                pct_change = (change / self.df['Close'].iloc[0]) * 100
                logger.info(f"  Total Change: Rs {change:.2f} ({pct_change:.2f}%)")

        if 'Volume' in self.df.columns:
            logger.info(f"\nVolume Statistics:")
            logger.info(f"  Avg Daily: {self.df['Volume'].mean():.0f} shares")
            logger.info(f"  Min: {self.df['Volume'].min():.0f} shares")
            logger.info(f"  Max: {self.df['Volume'].max():.0f} shares")

        logger.info("="*70 + "\n")


def main():
    """Main execution"""
    if len(sys.argv) < 2:
        logger.info("Usage: python process_adbl_download.py <input_file> [output_file]")
        logger.info("\nExample:")
        logger.info("  python process_adbl_download.py ADBL_sharesansar.csv")
        logger.info("  python process_adbl_download.py ADBL_raw_data.xlsx ADBL_cleaned.csv")
        return 1

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else 'ADBL_20years_daily_cleaned.csv'

    processor = ADBLDataProcessor()

    # Load data
    if not processor.load_data(input_file):
        return 1

    # Clean data
    if not processor.clean_data():
        return 1

    # Validate data
    processor.validate_data()

    # Print summary
    processor.print_summary()

    # Save cleaned data
    if processor.save_cleaned_data(output_file):
        logger.info("✓ Processing complete!")
        return 0
    else:
        return 1


if __name__ == "__main__":
    exit(main())
