import os
import pandas as pd
from pathlib import Path
from datetime import datetime

# Directory containing CSV files
csv_dir = r"c:\Users\ACER\Downloads\nepse_pipeline_project\nepse_pipeline_project"

# Get all individual stock *20years_daily.csv files (exclude aggregate files)
exclude_files = ['Finance_Stocks_20years_daily.csv', 'Hydro_Stocks_20years_daily.csv', 'Telecom_Stocks_20years_daily.csv', 'Insurance_Stocks_60companies_20years.csv']
csv_files = [f for f in Path(csv_dir).glob("*20years_daily.csv") if f.name not in exclude_files]

print(f"Analyzing {len(csv_files)} individual stock files")
print("=" * 100)

stocks_2012 = []
stocks_after_2012 = []

for csv_file in sorted(csv_files):
    try:
        # Read CSV (just first row to get start date)
        df = pd.read_csv(csv_file, nrows=1)

        if len(df) > 0:
            start_date = df['Date'].iloc[0]
            symbol = df['Symbol'].iloc[0] if 'Symbol' in df.columns else "Unknown"

            # Convert to datetime
            start_date_dt = pd.to_datetime(start_date)

            result = {
                'file': csv_file.name,
                'symbol': symbol,
                'start_date': start_date_dt.date()
            }

            if start_date_dt.date() == pd.to_datetime('2012-01-02').date():
                stocks_2012.append(result)
            else:
                stocks_after_2012.append(result)

    except Exception as e:
        print(f"  ✗ Error reading {csv_file.name}: {str(e)}")

print("\n" + "=" * 100)
print(f"\nSTOCKS STARTING FROM 2012-01-02: {len(stocks_2012)}")
print("-" * 100)
for stock in sorted(stocks_2012, key=lambda x: x['symbol']):
    print(f"  {stock['symbol']:<15} | File: {stock['file']:<35} | Start: {stock['start_date']}")

print("\n" + "=" * 100)
print(f"\nSTOCKS STARTING AFTER 2012: {len(stocks_after_2012)}")
print("-" * 100)
if stocks_after_2012:
    for stock in sorted(stocks_after_2012, key=lambda x: x['start_date']):
        print(f"  {stock['symbol']:<15} | File: {stock['file']:<35} | Start: {stock['start_date']}")
else:
    print("  None - All stocks start from 2012-01-02")

print("\n" + "=" * 100)
print(f"\nSUMMARY:")
print(f"  Total stocks analyzed: {len(stocks_2012) + len(stocks_after_2012)}")
print(f"  Stocks starting 2012-01-02: {len(stocks_2012)}")
print(f"  Stocks starting after 2012: {len(stocks_after_2012)}")
print("=" * 100)
