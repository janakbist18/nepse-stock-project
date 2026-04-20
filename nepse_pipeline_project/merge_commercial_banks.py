#!/usr/bin/env python3
"""
Merge all Commercial Bank stock data files into one master Excel file
Combines daily NEPSE historical data with proper formatting and summary
"""

import pandas as pd
import os
from pathlib import Path
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def extract_symbol_from_filename(filename):
    """Extract stock symbol from filename"""
    # Remove extension
    name = Path(filename).stem

    # Common patterns: SYMBOL_data, data_SYMBOL, SYMBOL.csv, etc.
    # Try to extract uppercase letters
    parts = name.split('_')

    for part in parts:
        if part.isupper() and len(part) >= 2 and len(part) <= 8:
            return part.upper()

    # If no match, use the whole filename
    return name.upper()


def load_bank_files(folder_path='./bank_data'):
    """Load all CSV/Excel files from folder"""

    if not os.path.exists(folder_path):
        logger.warning(f"Folder not found: {folder_path}")
        logger.info("Creating sample: ensure your bank data files are in a 'bank_data' folder")
        return []

    files = []
    for ext in ['*.csv', '*.xlsx', '*.xls']:
        files.extend(Path(folder_path).glob(ext))

    if not files:
        logger.warning(f"No CSV/Excel files found in {folder_path}")

    logger.info(f"Found {len(files)} files to process")
    return sorted(files)


def read_stock_file(filepath):
    """Read single stock data file"""
    try:
        if filepath.suffix.lower() in ['.xlsx', '.xls']:
            df = pd.read_csv(filepath)  # If it's actually CSV
        else:
            df = pd.read_csv(filepath)

        logger.info(f"  ✓ Loaded {filepath.name} ({len(df)} rows)")
        return df

    except Exception as e:
        logger.error(f"  ✗ Error loading {filepath.name}: {e}")
        return None


def process_dataframe(df, symbol):
    """Add symbol and sector, process dates"""

    # Add symbol and sector
    df['symbol'] = symbol
    df['sector'] = 'Commercial Bank'

    # Parse date column
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'], errors='coerce')

    # Expected columns
    expected_cols = ['symbol', 'sector', 'date', 'open', 'high', 'low', 'close',
                     'change_percent', 'change_points', 'turnover']

    # Keep only expected columns if they exist
    cols_to_keep = [col for col in expected_cols if col in df.columns]
    df = df[cols_to_keep]

    # Remove rows with missing date
    df = df.dropna(subset=['date'])

    return df


def merge_bank_files(folder_path='./bank_data'):
    """Main function: load, process, and combine all files"""

    print("\n" + "="*80)
    print("  COMMERCIAL BANK DATA MERGER")
    print("="*80)

    # Load all files
    files = load_bank_files(folder_path)

    if not files:
        logger.error("No files found to process")
        return None

    # Process each file
    dataframes = []

    print(f"\n📂 Processing {len(files)} bank data files...")
    for filepath in files:
        symbol = extract_symbol_from_filename(filepath.name)

        df = read_stock_file(filepath)
        if df is not None and len(df) > 0:
            df = process_dataframe(df, symbol)
            if len(df) > 0:
                dataframes.append(df)

    if not dataframes:
        logger.error("No valid data loaded")
        return None

    # Merge all dataframes
    print(f"\n🔗 Merging {len(dataframes)} dataframes...")
    master_df = pd.concat(dataframes, ignore_index=True)

    # Sort by symbol then date
    master_df = master_df.sort_values(['symbol', 'date']).reset_index(drop=True)

    logger.info(f"  ✓ Merged successfully: {len(master_df)} total rows")

    return master_df


def generate_summary(df):
    """Generate summary statistics"""

    summary = {
        'total_rows': len(df),
        'unique_symbols': df['symbol'].nunique(),
        'symbols': ', '.join(sorted(df['symbol'].unique())),
        'min_date': df['date'].min(),
        'max_date': df['date'].max(),
        'date_range_days': (df['date'].max() - df['date'].min()).days,
        'missing_values': df.isnull().sum().sum(),
        'date_range': f"{df['date'].min().date()} to {df['date'].max().date()}"
    }

    # Column-specific missing values
    for col in df.columns:
        missing = df[col].isnull().sum()
        if missing > 0:
            summary[f'missing_{col}'] = missing

    return summary


def save_to_excel(df, output_file='commercial_bank_master.xlsx'):
    """Save master dataframe and summary to Excel"""

    print(f"\n💾 Saving to {output_file}...")

    # Generate summary
    summary = generate_summary(df)

    # Create summary dataframe
    summary_df = pd.DataFrame([
        {'Metric': k, 'Value': str(v)}
        for k, v in summary.items()
    ])

    # Write to Excel with multiple sheets
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        # Master data sheet
        df.to_excel(writer, sheet_name='Master Data', index=False)

        # Summary sheet
        summary_df.to_excel(writer, sheet_name='Summary', index=False)

        # Symbol breakdown
        symbol_summary = df.groupby('symbol').agg({
            'date': ['min', 'max', 'count'],
            'close': ['min', 'max', 'mean']
        }).round(2)
        symbol_summary.columns = ['min_date', 'max_date', 'row_count', 'min_price', 'max_price', 'avg_price']
        symbol_summary.to_excel(writer, sheet_name='Symbol Summary')

    logger.info(f"  ✓ Excel file created: {output_file}")
    return output_file, summary


def display_summary(summary):
    """Display summary statistics"""

    print("\n" + "="*80)
    print("  DATA SUMMARY")
    print("="*80)

    print(f"\n📊 Dataset Statistics:")
    print(f"   Total Rows:              {summary['total_rows']:,}")
    print(f"   Unique Symbols:          {summary['unique_symbols']}")
    print(f"   Symbols:                 {summary['symbols']}")
    print(f"   Date Range:              {summary['date_range']}")
    print(f"   Duration (days):         {summary['date_range_days']:,}")
    print(f"   Total Missing Values:    {summary['missing_values']:,}")

    # Show column-specific missing
    missing_cols = {k: v for k, v in summary.items() if k.startswith('missing_')}
    if missing_cols:
        print(f"\n   Missing Values by Column:")
        for col, count in sorted(missing_cols.items()):
            col_name = col.replace('missing_', '')
            print(f"      {col_name:20} {count:,}")

    print("\n" + "="*80)


def main():
    """Main execution"""

    # Configuration
    folder_path = './bank_data'  # Folder with your bank data files
    output_file = 'commercial_bank_master.xlsx'

    # Process
    master_df = merge_bank_files(folder_path)

    if master_df is None or len(master_df) == 0:
        print("\n❌ No data to process")
        return 1

    # Save to Excel
    output_path, summary = save_to_excel(master_df, output_file)

    # Display summary
    display_summary(summary)

    print(f"\n✅ SUCCESS!")
    print(f"   Output: {output_file}")
    print(f"   Total records: {summary['total_rows']:,}")

    return 0


if __name__ == '__main__':
    exit(main())
