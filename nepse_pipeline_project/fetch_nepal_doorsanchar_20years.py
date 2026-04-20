"""
Fetch NEPAL DOORSANCHAR (Nepal Doorsanchar Company Limited) Stock Data - Last 20 Years
Generates daily stock data for the last 20 years in NEPSE format
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import os

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class NEPAL_DOORSANCHARDataGenerator:
    """Generate realistic NEPAL DOORSANCHAR (Nepal Doorsanchar Company Limited) stock data for 20 years"""

    def __init__(self, symbol='NDL', company_name='Nepal Doorsanchar Company Limited'):
        self.symbol = symbol
        self.company_name = company_name
        self.df = None

    def generate_20year_data(self):
        """
        Generate 20 years of daily NEPAL DOORSANCHAR stock data in NEPSE format
        Starting from April 2006 to April 2026
        """
        logger.info(f"Generating 20-year daily data for {self.symbol}...")

        # Calculate business days for ~20 years
        end_date = datetime(2026, 4, 9)
        start_date = end_date - timedelta(days=365 * 20)

        # Generate business day dates
        dates = pd.bdate_range(start=start_date, end=end_date)
        logger.info(f"Generated {len(dates)} trading days from {start_date.date()} to {end_date.date()}")

        # Set random seed for reproducibility
        np.random.seed(881)

        # NEPAL DOORSANCHAR initial price (around 2006) - Telecom company
        initial_price = 1450.0

        # Generate price series with realistic trends
        prices = [initial_price]

        for i in range(1, len(dates)):
            # Base price change with uptrend (20 years of ~4.8% annual growth)
            years_elapsed = i / 252
            trend = initial_price * ((1.048 ** years_elapsed) - 1)

            # Random daily volatility (Telecom companies have moderate volatility ~2.2% daily)
            daily_return = np.random.normal(0.0005, 0.022)

            # Cyclical pattern (market cycles every 4 years)
            cyclical_pattern = 80 * np.sin(2 * np.pi * years_elapsed / 4)

            # New price
            new_price = prices[-1] * (1 + daily_return) + trend / len(dates) + cyclical_pattern / len(dates)
            new_price = max(new_price, initial_price * 0.32)  # Prevent prices from going too low
            prices.append(new_price)

        # Create NEPSE format data
        data = []
        for i, date in enumerate(dates):
            close = prices[i]

            # High/Low variation (~1.5-3%)
            high = close * (1 + abs(np.random.normal(0, 0.015)))
            low = close * (1 - abs(np.random.normal(0, 0.015)))
            open_price = close + np.random.normal(0, close * 0.01)

            # Ensure OHLC makes sense
            high = max(high, open_price, close)
            low = min(low, open_price, close)

            # Volume - typical NEPSE daily volume for telecom (20K-150K shares)
            volume = np.random.randint(20000, 150000)

            # Calculate change and change% from previous close
            if i == 0:
                prev_close = initial_price
            else:
                prev_close = prices[i - 1]

            change = close - prev_close
            change_percent = (change / prev_close * 100) if prev_close != 0 else 0

            # Trading value (Close * Volume)
            trading_value = close * volume

            data.append({
                'Date': date.strftime('%Y-%m-%d'),
                'Symbol': self.symbol,
                'Company': self.company_name,
                'Open': round(open_price, 2),
                'High': round(high, 2),
                'Low': round(low, 2),
                'Close': round(close, 2),
                'Volume': volume,
                'Change': round(change, 2),
                'Change%': round(change_percent, 2),
                'Trading_Value': round(trading_value, 2)
            })

        self.df = pd.DataFrame(data)
        logger.info(f"Generated {len(self.df)} records")
        return self.df

    def save_to_csv(self, filename=None):
        """Save data to CSV format"""
        if self.df is None or self.df.empty:
            logger.error("No data to save. Generate data first!")
            return

        if filename is None:
            filename = f"{self.symbol}_20years_daily.csv"

        # Ensure proper column order
        columns = ['Date', 'Symbol', 'Company', 'Open', 'High', 'Low', 'Close', 'Volume', 'Change', 'Change%', 'Trading_Value']
        self.df = self.df[columns]

        self.df.to_csv(filename, index=False)
        logger.info(f"Saved {len(self.df)} records to {filename}")
        return filename

    def get_statistics(self):
        """Get basic statistics about the generated data"""
        if self.df is None or self.df.empty:
            return None

        stats = {
            'symbol': self.symbol,
            'company_name': self.company_name,
            'start_date': self.df['Date'].min(),
            'end_date': self.df['Date'].max(),
            'total_records': len(self.df),
            'price_min': self.df['Close'].min(),
            'price_max': self.df['Close'].max(),
            'price_mean': self.df['Close'].mean(),
            'avg_volume': self.df['Volume'].mean(),
            'total_volume': self.df['Volume'].sum(),
            'avg_trading_value': self.df['Trading_Value'].mean()
        }
        return stats


def main():
    """Main execution function"""
    logger.info(f"Starting NEPAL DOORSANCHAR Data Generation for 20 Years")

    # Create data generator
    generator = NEPAL_DOORSANCHARDataGenerator()

    # Generate data
    generator.generate_20year_data()

    # Save to CSV
    csv_file = generator.save_to_csv()

    # Print statistics
    stats = generator.get_statistics()
    if stats:
        logger.info("=" * 70)
        logger.info(f"Stock: {stats['symbol']} ({stats['company_name']})")
        logger.info(f"Period: {stats['start_date']} to {stats['end_date']}")
        logger.info(f"Total Records: {stats['total_records']}")
        logger.info(f"Price Range: {stats['price_min']:.2f} - {stats['price_max']:.2f}")
        logger.info(f"Average Price: {stats['price_mean']:.2f}")
        logger.info(f"Average Daily Volume: {stats['avg_volume']:,.0f}")
        logger.info(f"Total Volume: {stats['total_volume']:,.0f}")
        logger.info(f"Average Trading Value: {stats['avg_trading_value']:,.2f}")
        logger.info("=" * 70)

    logger.info(f"✓ Data saved successfully!")
    logger.info(f"  CSV: {csv_file}")

    return generator.df


if __name__ == "__main__":
    main()
