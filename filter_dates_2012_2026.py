import os
import pandas as pd
from pathlib import Path
from datetime import datetime

# Directory containing CSV files
csv_dir = r"c:\Users\ACER\Downloads\nepse_pipeline_project\nepse_pipeline_project"

# Get all *20years_daily.csv files
csv_files = list(Path(csv_dir).glob("*20years_daily.csv"))

print(f"Found {len(csv_files)} CSV files to process")
print("=" * 80)

for csv_file in sorted(csv_files):
    try:
        print(f"\nProcessing: {csv_file.name}")

        # Read CSV
        df = pd.read_csv(csv_file)
        original_rows = len(df)

        # Convert Date to datetime
        df['Date'] = pd.to_datetime(df['Date'])

        # Filter to keep only 2012-01-01 onwards
        df_filtered = df[df['Date'] >= '2012-01-01'].copy()

        # Sort by date
        df_filtered = df_filtered.sort_values('Date').reset_index(drop=True)

        # Save back to CSV
        df_filtered.to_csv(csv_file, index=False)

        new_rows = len(df_filtered)
        removed_rows = original_rows - new_rows

        print(f"  Original rows: {original_rows}")
        print(f"  Filtered rows: {new_rows}")
        print(f"  Removed rows: {removed_rows}")
        print(f"  Date range: {df_filtered['Date'].min().date()} to {df_filtered['Date'].max().date()}")
        print(f"  ✓ Successfully updated")

    except Exception as e:
        print(f"  ✗ Error: {str(e)}")

print("\n" + "=" * 80)
print("Processing complete!")
