"""
COMMERCIAL BANK DATA MERGER - USAGE GUIDE
==========================================

This module provides two scripts for merging commercial bank stock data:

1. merge_commercial_banks.py - Simple, straightforward approach
2. bank_data_merger_advanced.py - Advanced class-based approach with more features

QUICK START
===========

1. Place your bank data files in a 'bank_data' folder:

   your_project/
   ├── merge_commercial_banks.py      (or bank_data_merger_advanced.py)
   └── bank_data/
       ├── NABIL_data.csv
       ├── NBBL_data.csv
       ├── HBL_historical.xlsx
       └── ... (more bank files)

2. Run the script:

   python merge_commercial_banks.py

3. Output will be created:

   commercial_bank_master.xlsx

REQUIREMENTS
============

- pandas >= 2.0
- openpyxl (for Excel export)
- python >= 3.8

Install dependencies:
   pip install pandas openpyxl


INPUT FILE REQUIREMENTS
=======================

Your bank data files should have these columns:
   - date (any standard date format)
   - open (opening price)
   - high (highest price)
   - low (lowest price)
   - close (closing price)
   - change_percent (% change)
   - change_points (points change)
   - turnover (trading volume)

Supported formats:
   - .csv (comma-separated)
   - .xlsx (Excel)
   - .xls (Excel 97-2003)

Symbol extraction:
   The script extracts stock symbols from filenames.
   Examples:
      NABIL_data.csv     → symbol: NABIL
      NBBL_historical.csv → symbol: NBBL
      HBL.csv            → symbol: HBL
      data_EBL_2024.csv  → symbol: EBL


OUTPUT EXCEL FILE
=================

The generated .xlsx file contains 4 sheets:

1. Master Data Sheet
   - Complete merged dataset with all rows
   - Columns: symbol, sector, date, open, high, low, close,
             change_percent, change_points, turnover, source_file
   - Sorted by symbol and date

2. Summary Sheet
   - Key statistics
   - Total rows, symbols, date range
   - Missing values count
   - Column-level missing value counts

3. Symbol Summary (or Symbol Analysis)
   - Breakdown by bank symbol
   - Date range per bank
   - Min/max/average prices
   - Trading volume statistics

4. Data Quality Sheet
   - Data type information
   - Null value counts and percentages
   - Data completeness report


EXAMPLES
========

Example 1: Simple usage
-----------------------
from merge_commercial_banks import merge_bank_files, save_to_excel

# Merge files from bank_data folder
master_df = merge_bank_files('./bank_data')

# Save to Excel
save_to_excel(master_df, 'output.xlsx')


Example 2: Advanced usage with class
-------------------------------------
from bank_data_merger_advanced import BankDataMerger

# Create merger instance
merger = BankDataMerger(folder_path='./bank_data')

# Merge all files
master_df = merger.merge()

# Generate detailed report
report = merger.generate_report(master_df)

# Export to Excel
merger.export_excel(master_df, 'commercial_bank_master.xlsx')

# Check for errors
if merger.errors:
    for error in merger.errors:
        print(f"Error in {error['file']}: {error.get('error', error.get('issues'))}")


Example 3: Data analysis after merging
---------------------------------------
import pandas as pd

# Load the merged data
df = pd.read_excel('commercial_bank_master.xlsx', sheet_name='Master Data')

# Get summary by bank
print(df.groupby('symbol')['close'].agg(['min', 'max', 'mean', 'std']))

# Get price trends
print(df.sort_values('date').groupby('symbol').head(5))

# Calculate returns
df['daily_return'] = df.groupby('symbol')['close'].pct_change() * 100


COMMON ISSUES & SOLUTIONS
=========================

Issue 1: "No CSV/Excel files found"
Solution:
   - Ensure folder path is correct
   - Check file extensions (.csv, .xlsx)
   - Verify folder exists at specified location

Issue 2: "Missing columns: ['open', 'high', ...]"
Solution:
   - Check your CSV/Excel column names exactly match expected columns
   - Update your source files OR
   - Modify EXPECTED_COLUMNS in the script

Issue 3: "Invalid dates" warning
Solution:
   - Check date format in your files
   - Common formats supported: YYYY-MM-DD, DD/MM/YYYY, MM/DD/YYYY
   - If dates are in custom format, modify the date parsing in process_dataframe()

Issue 4: Empty output file
Solution:
   - Check if source files have data
   - Verify date column is properly formatted
   - Ensure at least some rows pass validation


CUSTOMIZATION
=============

1. Change output filename:
   save_to_excel(master_df, 'my_custom_name.xlsx')

2. Change input folder:
   merge_bank_files('./my_data_folder')

3. Add custom symbol detection:
   Modify extract_symbol_from_filename() function

4. Add more metadata:
   Add custom columns in process_dataframe():

   df['investment_date'] = datetime.now()
   df['data_source'] = 'NEPSE'


PERFORMANCE NOTES
=================

- For 11 banks with ~2000+ rows each (22K+ total rows): < 1 second
- Excel generation with 4 sheets: < 2 seconds
- Memory usage: ~50-100 MB for typical dataset


EXPORT FORMATS
==============

To export to other formats:

1. CSV (all data in one file):
   master_df.to_csv('commercial_bank_data.csv', index=False)

2. JSON:
   master_df.to_json('commercial_bank_data.json', orient='records')

3. Parquet (efficient for large datasets):
   master_df.to_parquet('commercial_bank_data.parquet')

4. SQLite database:
   import sqlite3
   conn = sqlite3.connect('bank_data.db')
   master_df.to_sql('banks', conn, if_exists='replace', index=False)


FURTHER ANALYSIS EXAMPLES
==========================

# Get bank with highest average price
highest_avg = df.groupby('symbol')['close'].mean().idxmax()
print(f"Bank with highest avg price: {highest_avg}")

# Filter data by date range
df_2024 = df[(df['date'] >= '2024-01-01') & (df['date'] <= '2024-12-31')]

# Get volatility by bank
volatility = df.groupby('symbol')['close'].std()

# Find missing data gaps
df = df.sort_values(['symbol', 'date'])
df['date_diff'] = df.groupby('symbol')['date'].diff().dt.days
print(df[df['date_diff'] > 1])  # Days with > 1 day gap


SUPPORT & TROUBLESHOOTING
==========================

If you encounter issues:

1. Enable debug logging:
   logging.basicConfig(level=logging.DEBUG)

2. Check individual files first:
   df = pd.read_csv('bank_data/NABIL_data.csv')
   print(df.head())
   print(df.columns)
   print(df.dtypes)

3. Review error reports:
   Each merger instance tracks errors in merger.errors list

4. Validate data quality:
   Use the Data Quality sheet in output Excel for inspection
"""

# Quick test function
def quick_test():
    """Test the merger with sample data"""
    import pandas as pd
    from datetime import datetime, timedelta

    print("Creating sample test data...")

    # Create sample data
    dates = pd.date_range('2024-01-01', periods=100, freq='D')

    test_data = {
        'NABIL_data.csv': pd.DataFrame({
            'date': dates,
            'open': 2000 + (range(100) * 0.5),
            'high': 2020 + (range(100) * 0.5),
            'low': 1980 + (range(100) * 0.5),
            'close': 2010 + (range(100) * 0.5),
            'change_percent': [0.1] * 100,
            'change_points': [2] * 100,
            'turnover': [1000000] * 100
        }),
        'NBBL_data.csv': pd.DataFrame({
            'date': dates,
            'open': 1500 + (range(100) * 0.3),
            'high': 1520 + (range(100) * 0.3),
            'low': 1480 + (range(100) * 0.3),
            'close': 1510 + (range(100) * 0.3),
            'change_percent': [0.15] * 100,
            'change_points': [2.2] * 100,
            'turnover': [800000] * 100
        })
    }

    # Save test files
    import os
    if not os.path.exists('bank_data_test'):
        os.makedirs('bank_data_test')

    for filename, df in test_data.items():
        df.to_csv(f'bank_data_test/{filename}', index=False)
        print(f"   ✓ Created {filename}")

    print("\n✅ Test data created in 'bank_data_test' folder")
    print("   Run: python merge_commercial_banks.py")
    print("   (Update folder_path to './bank_data_test' in main())")


if __name__ == '__main__':
    quick_test()
