#!/usr/bin/env python3
"""
Advanced Bank Data Merger - Extended utilities
Additional functions for data cleaning, validation, and analysis
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class BankDataMerger:
    """Class-based approach for merging bank data"""

    EXPECTED_COLUMNS = [
        'open', 'high', 'low', 'close',
        'change_percent', 'change_points', 'turnover', 'date'
    ]

    COMMERCIAL_BANKS = [
        'NABIL', 'NIB', 'NBBL', 'EBL', 'HBL', 'JBBL',
        'MBL', 'KBBL', 'SBL', 'ADBL', 'PRVU'
    ]

    def __init__(self, folder_path='./bank_data'):
        self.folder_path = Path(folder_path)
        self.data = []
        self.errors = []

    def load_all_files(self):
        """Load all CSV/Excel files from folder"""

        if not self.folder_path.exists():
            logger.warning(f"Folder not found: {self.folder_path}")
            return []

        files = []
        for ext in ['*.csv', '*.xlsx', '*.xls']:
            files.extend(self.folder_path.glob(ext))

        logger.info(f"Found {len(files)} files in {self.folder_path}")
        return sorted(files)

    def extract_symbol(self, filename):
        """Extract stock symbol from filename intelligently"""

        name = Path(filename).stem

        # Try to match known bank symbols
        upper_name = name.upper()
        for bank in self.COMMERCIAL_BANKS:
            if bank in upper_name:
                return bank

        # Extract uppercase letters
        parts = name.split('_')
        for part in parts:
            if part.isupper() and 2 <= len(part) <= 8:
                return part

        return name.upper()

    def validate_dataframe(self, df, filepath):
        """Validate data integrity"""

        issues = []

        # Check columns
        missing_cols = [col for col in self.EXPECTED_COLUMNS if col not in df.columns]
        if missing_cols:
            issues.append(f"Missing columns: {missing_cols}")

        # Check date column
        if 'date' in df.columns:
            invalid_dates = df['date'].isnull().sum()
            if invalid_dates > 0:
                issues.append(f"Invalid dates: {invalid_dates} rows")

        # Check numeric columns
        numeric_cols = ['open', 'high', 'low', 'close', 'change_percent', 'change_points', 'turnover']
        for col in numeric_cols:
            if col in df.columns:
                try:
                    pd.to_numeric(df[col], errors='coerce')
                except:
                    issues.append(f"Non-numeric data in {col}")

        if issues:
            self.errors.append({
                'file': filepath.name,
                'issues': issues
            })
            return False

        return True

    def process_file(self, filepath):
        """Load and process single file"""

        try:
            # Read file
            if filepath.suffix.lower() in ['.xlsx', '.xls']:
                df = pd.read_excel(filepath)
            else:
                df = pd.read_csv(filepath)

            if len(df) == 0:
                logger.warning(f"  Empty file: {filepath.name}")
                return None

            # Validate
            if not self.validate_dataframe(df, filepath):
                logger.warning(f"  Validation failed: {filepath.name}")
                return None

            # Extract symbol
            symbol = self.extract_symbol(filepath.name)

            # Parse dates
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], errors='coerce')

            # Add metadata
            df['symbol'] = symbol
            df['sector'] = 'Commercial Bank'
            df['source_file'] = filepath.name

            # Ensure numeric columns
            numeric_cols = ['open', 'high', 'low', 'close', 'change_percent', 'change_points', 'turnover']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')

            # Sort by date
            df = df.sort_values('date').reset_index(drop=True)

            logger.info(f"  ✓ {filepath.name:30} | Symbol: {symbol:6} | Rows: {len(df):,}")

            return df

        except Exception as e:
            logger.error(f"  ✗ Error loading {filepath.name}: {e}")
            self.errors.append({
                'file': filepath.name,
                'error': str(e)
            })
            return None

    def merge(self):
        """Load all files and merge"""

        files = self.load_all_files()

        if not files:
            logger.error("No files found")
            return None

        logger.info(f"\n📂 Processing {len(files)} files:\n")

        dataframes = []
        for filepath in files:
            df = self.process_file(filepath)
            if df is not None and len(df) > 0:
                dataframes.append(df)

        if not dataframes:
            logger.error("No valid data processed")
            return None

        # Combine
        logger.info(f"\n🔗 Combining {len(dataframes)} dataframes...")
        master = pd.concat(dataframes, ignore_index=True)
        master = master.sort_values(['symbol', 'date']).reset_index(drop=True)

        logger.info(f"   ✓ Total rows: {len(master):,}")

        return master

    def generate_report(self, df):
        """Generate comprehensive summary report"""

        if df is None or len(df) == 0:
            return None

        report = {
            'total_rows': len(df),
            'unique_symbols': df['symbol'].nunique(),
            'symbols_list': sorted(df['symbol'].unique().tolist()),
            'min_date': df['date'].min(),
            'max_date': df['date'].max(),
            'date_range_days': (df['date'].max() - df['date'].min()).days,
            'total_missing_values': df.isnull().sum().sum(),
            'errors_loading': len(self.errors)
        }

        # Column statistics
        report['column_missing_values'] = df.isnull().sum().to_dict()

        # Price statistics
        report['price_stats'] = {
            'min_close': df['close'].min(),
            'max_close': df['close'].max(),
            'avg_close': df['close'].mean(),
        }

        return report

    def export_excel(self, master_df, output_file='commercial_bank_master.xlsx'):
        """Export to multi-sheet Excel"""

        logger.info(f"\n💾 Exporting to {output_file}...")

        report = self.generate_report(master_df)

        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # Sheet 1: Master data
            master_df.to_excel(writer, sheet_name='Master Data', index=False)

            # Sheet 2: Summary statistics
            summary_list = [
                ['Metric', 'Value'],
                ['Total Rows', f"{report['total_rows']:,}"],
                ['Unique Symbols', report['unique_symbols']],
                ['Symbols', ', '.join(report['symbols_list'])],
                ['Date Range', f"{report['min_date'].date()} to {report['max_date'].date()}"],
                ['Duration (days)', f"{report['date_range_days']:,}"],
                ['Total Missing Values', f"{report['total_missing_values']:,}"],
                ['', ''],
                ['Column', 'Missing Count'],
            ]
            for col, count in report['column_missing_values'].items():
                summary_list.append([col, count])

            summary_sheet = pd.DataFrame(summary_list[1:], columns=summary_list[0])
            summary_sheet.to_excel(writer, sheet_name='Summary', index=False)

            # Sheet 3: Symbol breakdown
            symbol_agg = master_df.groupby('symbol').agg({
                'date': ['min', 'max', 'count'],
                'close': ['min', 'max', 'mean'],
                'turnover': ['sum', 'mean']
            }).round(2)
            symbol_agg.columns = ['min_date', 'max_date', 'record_count',
                                   'min_price', 'max_price', 'avg_price',
                                   'total_turnover', 'avg_turnover']
            symbol_agg.to_excel(writer, sheet_name='Symbol Analysis')

            # Sheet 4: Data quality
            quality_data = []
            for col in master_df.columns:
                quality_data.append({
                    'Column': col,
                    'Type': str(master_df[col].dtype),
                    'Non-Null': master_df[col].notna().sum(),
                    'Null': master_df[col].isna().sum(),
                    'Null %': f"{(master_df[col].isna().sum() / len(master_df) * 100):.2f}%"
                })

            quality_df = pd.DataFrame(quality_data)
            quality_df.to_excel(writer, sheet_name='Data Quality', index=False)

        logger.info(f"   ✓ Exported successfully: {output_file}")
        return output_file


def main():
    """Main execution"""

    # Setup
    folder_path = './bank_data'
    output_file = 'commercial_bank_master.xlsx'

    # Create merger
    merger = BankDataMerger(folder_path)

    # Merge data
    master_df = merger.merge()

    if master_df is None or len(master_df) == 0:
        print("\n❌ No data to process")
        return 1

    # Generate report
    report = merger.generate_report(master_df)

    # Export
    merger.export_excel(master_df, output_file)

    # Display report
    print("\n" + "="*80)
    print("  DATA SUMMARY")
    print("="*80)
    print(f"\n📊 Dataset Statistics:")
    print(f"   Total Rows:              {report['total_rows']:,}")
    print(f"   Unique Symbols:          {report['unique_symbols']}")
    print(f"   Symbols:                 {', '.join(report['symbols_list'])}")
    print(f"   Date Range:              {report['min_date'].date()} to {report['max_date'].date()}")
    print(f"   Duration:                {report['date_range_days']:,} days")
    print(f"   Missing Values:          {report['total_missing_values']:,}")

    print(f"\n💰 Price Statistics:")
    print(f"   Min Close:              Rs. {report['price_stats']['min_close']:,.2f}")
    print(f"   Max Close:              Rs. {report['price_stats']['max_close']:,.2f}")
    print(f"   Avg Close:              Rs. {report['price_stats']['avg_close']:,.2f}")

    if merger.errors:
        print(f"\n⚠️  Errors Loading Files: {len(merger.errors)}")
        for err in merger.errors:
            print(f"   - {err['file']}")

    print("\n" + "="*80)
    print(f"\n✅ SUCCESS! Output: {output_file}")

    return 0


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(message)s'
    )
    exit(main())
