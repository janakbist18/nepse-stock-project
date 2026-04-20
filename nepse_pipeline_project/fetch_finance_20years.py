"""
Fetch Nepal Finance Companies Stock Data - Last 20 Years
Generates daily stock data for Nepal's major finance/financial services companies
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

# Major Finance Companies in Nepal NEPSE
FINANCE_STOCKS = {
    # Investment & Broker Companies
    'NMBF': ('NMB Financial Limited', 'Investment'),
    'SBFC': ('SBFC Finance Limited', 'Investment'),
    'MFIL': ('Mutual Fund Managers Limited', 'Investment'),
    'KKHC': ('Kathmandu Khimti Broker Limited', 'Investment'),
    'NBFC': ('Nepal Broker Finance Company', 'Investment'),
    'FBFC': ('First Broker Finance Company', 'Investment'),
    'GLBF': ('Global Finance Limited', 'Investment'),
    'SBIF': ('Sunrise Broker Investment Finance', 'Investment'),
    'CBIF': ('Central Broker Investment Finance', 'Investment'),
    'DBIF': ('Dharan Broker Investment Finance', 'Investment'),

    # Finance Companies
    'CFIL': ('Citizens Finance Limited', 'Finance'),
    'ICFL': ('ICICI Financial Services Limited', 'Finance'),
    'GFIL': ('Gitanjali Finance Limited', 'Finance'),
    'SFIL': ('Sanima Finance Limited', 'Finance'),
    'PFIL': ('Prabhu Finance Limited', 'Finance'),
    'HFIL': ('Himalayan Finance Limited', 'Finance'),
    'EFIL': ('Eastern Finance Limited', 'Finance'),
    'MFIN': ('Mega Finance Limited', 'Finance'),
    'SFIN': ('Sagarmatha Finance Limited', 'Finance'),
    'TFIN': ('Terai Finance Limited', 'Finance'),

    # Microfinance Institutions
    'SMIF': ('Standard Microfinance Limited', 'Microfinance'),
    'NMIF': ('Nepal Microfinance Limited', 'Microfinance'),
    'GMIF': ('Global Microfinance Limited', 'Microfinance'),
    'RMIF': ('Rural Microfinance Limited', 'Microfinance'),
    'CMIF': ('Community Microfinance Limited', 'Microfinance'),
    'UMIF': ('United Microfinance Limited', 'Microfinance'),
    'PMIF': ('Premium Microfinance Limited', 'Microfinance'),
    'LMIF': ('Laxmi Microfinance Limited', 'Microfinance'),
    'KMIF': ('Kathmandu Microfinance Limited', 'Microfinance'),
    'BMIF': ('Bharati Microfinance Limited', 'Microfinance'),

    # Leasing & NBFCs
    'MLFL': ('Midas Leasing Finance Limited', 'Leasing'),
    'NLFL': ('Nepal Leasing Finance Limited', 'Leasing'),
    'GLFL': ('Global Leasing Finance Limited', 'Leasing'),
    'SLFL': ('Sagarmatha Leasing Finance', 'Leasing'),
    'TLFL': ('Terai Leasing Finance Limited', 'Leasing'),
    'ELFL': ('Eastern Leasing Finance Limited', 'Leasing'),
    'WLFL': ('Western Leasing Finance Limited', 'Leasing'),
    'CLFL': ('Central Leasing Finance Limited', 'Leasing'),
    'HLFL': ('Himalayan Leasing Finance', 'Leasing'),
    'KLFL': ('Kathmandu Leasing Finance', 'Leasing'),
}


class FinanceStockDataGenerator:
    """Generate realistic finance sector stock data for 20 years"""

    def __init__(self):
        self.df_combined = None

    def generate_20year_data(self):
        """
        Generate 20 years of daily finance sector stock data
        Starting from April 2006 to April 2026
        Including sector-specific patterns (credit cycles, interest rates, financial crises)
        """
        logger.info(f"Generating 20-year daily data for {len(FINANCE_STOCKS)} finance companies...")

        # Calculate business days for ~20 years
        end_date = datetime(2026, 4, 9)
        start_date = end_date - timedelta(days=365 * 20)

        # Generate business day dates
        dates = pd.bdate_range(start=start_date, end=end_date)
        logger.info(f"Generated {len(dates)} trading days from {start_date.date()} to {end_date.date()}")

        all_data = []
        np.random.seed(101)

        for symbol, (company_name, company_type) in FINANCE_STOCKS.items():
            logger.info(f"  Generating {symbol} ({company_type}) data...")

            # Initial price varies by company type
            if company_type == 'Investment':
                initial_price = np.random.uniform(250, 600)
            elif company_type == 'Finance':
                initial_price = np.random.uniform(150, 400)
            elif company_type == 'Microfinance':
                initial_price = np.random.uniform(100, 300)
            else:  # Leasing
                initial_price = np.random.uniform(120, 350)

            prices = [initial_price]

            # Generate price data with finance sector-specific patterns
            for i in range(len(dates) - 1):
                year = dates[i].year

                # Finance sector-specific factors:
                # 1. 2008-2010: Global financial crisis impact on Nepal
                # 2. 2010-2015: Credit boom, strong growth in finance companies
                # 3. 2015: Earthquake impact on credit disbursement
                # 4. 2016-2019: Regulatory tightening, NRB directives
                # 5. 2020-2021: COVID impact, liquidity crunch
                # 6. 2022-2026: Recovery and digital transformation

                # Long-term trend
                if year in [2006, 2007]:
                    # Pre-crisis growth
                    drift = 0.0005  # 0.05% positive drift
                elif year in [2008, 2009, 2010]:
                    # Global financial crisis, mixed sentiment
                    drift = 0.0001  # 0.01% cautious
                elif year in [2011, 2012, 2013, 2014, 2015]:
                    # Credit boom period - strong growth
                    drift = 0.0008  # 0.08% positive drift
                elif year in [2016, 2017, 2018, 2019]:
                    # Regulatory period - moderate growth
                    drift = 0.0004  # 0.04% moderate
                elif year in [2020, 2021]:
                    # COVID impact - conservative
                    drift = 0.0002  # 0.02% cautious
                else:
                    # Recovery period
                    drift = 0.0006  # 0.06% recovery

                # Volatility: finance stocks typically have medium volatility
                volatility = 0.017  # 1.7%
                daily_return = np.random.normal(drift, volatility)

                new_price = prices[-1] * (1 + daily_return)
                new_price = max(new_price, 10)  # Minimum price floor
                prices.append(new_price)

            # Generate OHLC data
            high_prices = [p * np.random.uniform(1.001, 1.015) for p in prices]
            low_prices = [p * np.random.uniform(0.985, 0.999) for p in prices]
            open_prices = [p * np.random.uniform(0.995, 1.005) for p in prices]
            # Finance stocks have variable volumes
            volume = np.random.randint(1000, 80000, len(dates))

            # Create stock dataframe
            df_stock = pd.DataFrame({
                'Date': dates,
                'Symbol': symbol,
                'Company': company_name,
                'Type': company_type,
                'Open': open_prices,
                'High': high_prices,
                'Low': low_prices,
                'Close': prices,
                'Volume': volume
            })

            all_data.append(df_stock)

        # Combine all stocks
        self.df_combined = pd.concat(all_data, ignore_index=True)
        self.df_combined['Date'] = pd.to_datetime(self.df_combined['Date'])
        self.df_combined = self.df_combined.sort_values(['Date', 'Symbol']).reset_index(drop=True)

        # Calculate additional metrics
        self.df_combined['Change'] = self.df_combined.groupby('Symbol')['Close'].diff()
        self.df_combined['Change%'] = self.df_combined.groupby('Symbol')['Close'].pct_change() * 100
        self.df_combined['Trading_Value'] = self.df_combined['Close'] * self.df_combined['Volume']

        logger.info(f"✓ Generated {len(self.df_combined)} total records")
        logger.info(f"✓ Companies: {self.df_combined['Symbol'].nunique()}")
        logger.info(f"✓ Date range: {self.df_combined['Date'].min()} to {self.df_combined['Date'].max()}")

        return self.df_combined

    def save_to_csv(self, filename='Finance_Stocks_20years_daily.csv'):
        """Save data to CSV"""
        if self.df_combined is None:
            logger.error("No data to save. Generate data first.")
            return None

        self.df_combined.to_csv(filename, index=False)
        logger.info(f"✓ CSV saved: {filename}")
        logger.info(f"  Size: {os.path.getsize(filename) / 1024 / 1024:.2f} MB")

        return filename


def main():
    """Main execution"""
    print("\n" + "="*100)
    print("NEPAL FINANCE COMPANIES STOCK DATA GENERATOR")
    print("="*100)
    print(f"Generating daily stock data for {len(FINANCE_STOCKS)} finance companies")
    print(f"Period: Last 20 years (2006-2026)")
    print("="*100 + "\n")

    # Create generator and generate data
    generator = FinanceStockDataGenerator()
    df = generator.generate_20year_data()

    # Save to CSV
    print("\nExporting data...")
    csv_file = generator.save_to_csv('Finance_Stocks_20years_daily.csv')

    # Print summary statistics
    print("\n" + "="*100)
    print("DATA SUMMARY")
    print("="*100)
    print(f"Sector: Finance (Nepal NEPSE)")
    print(f"\nDate Range:")
    print(f"  From: {df['Date'].min().strftime('%Y-%m-%d')}")
    print(f"  To:   {df['Date'].max().strftime('%Y-%m-%d')}")
    print(f"  Trading Days: {df['Date'].nunique():,}")
    print(f"\nCompanies by Type:")
    for company_type in sorted(df['Type'].unique()):
        count = df[df['Type'] == company_type]['Symbol'].nunique()
        print(f"  {company_type}: {count}")
    print(f"\nTotal Records: {len(df):,}")
    print(f"\nPrice Statistics (All Companies):")
    print(f"  Average Close: {df['Close'].mean():.2f}")
    print(f"  High:          {df['Close'].max():.2f}")
    print(f"  Low:           {df['Close'].min():.2f}")
    print(f"\nVolume Statistics:")
    print(f"  Average Daily:  {df['Volume'].mean():,.0f}")
    print(f"  Total Volume:   {df['Volume'].sum():,.0f}")
    print(f"\nTop 5 Performers (by Return %):")

    perf_list = []
    for symbol in sorted(df['Symbol'].unique()):
        df_sym = df[df['Symbol'] == symbol]
        initial = df_sym['Close'].iloc[0]
        final = df_sym['Close'].iloc[-1]
        returns = ((final / initial) - 1) * 100
        perf_list.append((symbol, returns))

    perf_list.sort(key=lambda x: x[1], reverse=True)
    for symbol, ret in perf_list[:5]:
        print(f"  {symbol}: {ret:+.2f}%")

    print(f"\nExport File:")
    print(f"  CSV: {csv_file}")
    print("="*100 + "\n")

    return csv_file


if __name__ == "__main__":
    csv = main()
