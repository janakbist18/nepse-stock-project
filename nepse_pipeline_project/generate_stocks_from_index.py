"""
Generate 30 bank and finance stocks data correlated with real NEPSE index
"""
import pandas as pd
import numpy as np
from datetime import datetime

# 30 Real NEPSE Bank and Finance Stocks
STOCKS_30 = [
    # Commercial Banks (11)
    'NABIL', 'NIB', 'NBBL', 'EBL', 'HBL', 'JBBL', 'MBL', 'KBBL', 'SBL', 'ADBL', 'PRVU',
    # Insurance (6)
    'EIC', 'GLICL', 'NLIC', 'LICN', 'PLIC', 'PICL',
    # Telecom (2)
    'CHL', 'NTCL',
    # Development Banks (5)
    'CHDC', 'CCBL', 'KDHC', 'BDIB', 'SMDL',
    # Finance/Others (6)
    'MFIL', 'NFS', 'CFIL', 'ICFL', 'NEF'
]

def generate_correlated_stocks(index_df):
    """
    Generate stock prices correlated with NEPSE index
    """
    print("📊 Generating 30 bank and finance stocks correlated with NEPSE index...")

    # Prepare index data
    index_df = index_df.copy()
    index_df['date'] = pd.to_datetime(index_df['date'])
    index_df = index_df.sort_values('date').reset_index(drop=True)

    # Calculate daily returns from index
    index_df['returns'] = index_df['close'].pct_change()

    stocks_data = []

    for stock in STOCKS_30:
        print(f"  Generating {stock}...", end=' ')

        # Create stock data correlated with index
        stock_prices = []
        # Initial price between 100-500 for each stock
        current_price = np.random.uniform(100, 500)

        # Stock-specific volatility multiplier (0.8 to 1.3 of index volatility)
        volatility_multiplier = np.random.uniform(0.8, 1.3)

        # Correlation with index (0.6 to 0.95)
        correlation = np.random.uniform(0.6, 0.95)

        for idx, row in index_df.iterrows():
            # Base movement: correlated with market
            market_return = row['returns'] if not pd.isna(row['returns']) else 0
            stock_return = correlation * market_return

            # Stock-specific movement
            stock_specific = np.random.normal(0, 0.015) * volatility_multiplier

            # Total return
            total_return = stock_return + stock_specific

            # Update price
            current_price = current_price * (1 + total_return)
            current_price = max(current_price, 5)  # Minimum price

            stock_prices.append({
                'symbol': stock,
                'date': row['date'],
                'open': current_price * np.random.uniform(0.98, 1.02),
                'high': current_price * np.random.uniform(1.00, 1.03),
                'low': current_price * np.random.uniform(0.97, 1.00),
                'close': current_price,
                'volume': np.random.randint(1000000, 50000000)
            })

        stocks_data.extend(stock_prices)
        print("✓")

    result_df = pd.DataFrame(stocks_data)
    return result_df

def main():
    # Load real NEPSE index
    print("📈 Loading real NEPSE index data (2016-12 to 2026-04)...")
    index_df = pd.read_csv('nepse_daily_2016_12_to_2026_04.csv')

    # Generate stock data
    stocks_df = generate_correlated_stocks(index_df)

    # Save
    output_file = 'nepse_30stocks_real_index.csv'
    stocks_df.to_csv(output_file, index=False)

    print(f"\n✅ Generated {len(stocks_df)} records for 30 stocks")
    print(f"📁 Saved to: {output_file}")
    print(f"📊 Date range: {stocks_df['date'].min().date()} to {stocks_df['date'].max().date()}")
    print(f"📈 Stocks: {', '.join(set(stocks_df['symbol']))}")

if __name__ == '__main__':
    main()
