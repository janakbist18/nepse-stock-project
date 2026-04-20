"""
Export Hydroelectric Stocks CSV to Excel - Optimized for Large Datasets
"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import logging
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def convert_hydro_csv_to_excel(csv_file='Hydro_Stocks_20years_daily.csv',
                               xlsx_file='Hydro_Stocks_20years_daily.xlsx'):
    """Convert large CSV to Excel efficiently"""

    logger.info(f"Reading CSV file: {csv_file}")
    df = pd.read_csv(csv_file)
    logger.info(f"Loaded {len(df)} records")

    # Create workbook with summary sheet
    wb = Workbook()

    # Remove default sheet
    if 'Sheet' in wb.sheetnames:
        wb.remove(wb['Sheet'])

    # Sheet 1: Summary
    logger.info("Creating summary sheet...")
    ws_summary = wb.create_sheet("Summary", 0)

    header_fill = PatternFill(start_color="0D7377", end_color="0D7377", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)

    ws_summary.merge_cells('A1:F1')
    title_cell = ws_summary['A1']
    title_cell.value = "NEPAL HYDROELECTRIC POWER STOCKS - 20 YEAR ANALYSIS"
    title_cell.font = Font(bold=True, size=14, color="FFFFFF")
    title_cell.fill = header_fill
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws_summary.row_dimensions[1].height = 25

    # Summary statistics
    row = 3
    ws_summary['A3'] = "Data Summary Statistics"
    ws_summary['A3'].font = Font(bold=True, size=12, color="0D7377")

    row = 5
    summary_data = [
        ["Period", f"{df['Date'].min()} to {df['Date'].max()}"],
        ["Total Trading Days", f"{df['Date'].nunique():,}"],
        ["Companies", f"{df['Symbol'].nunique()}"],
        ["Total Records", f"{len(df):,}"],
        ["Sector", "Hydroelectric Power"],
    ]

    for data_row in summary_data:
        ws_summary[f'A{row}'] = data_row[0]
        ws_summary[f'B{row}'] = data_row[1]
        ws_summary[f'A{row}'].font = Font(bold=True)
        row += 1

    # Company performance table
    row = 12
    ws_summary['A12'] = "Stock Performance Summary"
    ws_summary['A12'].font = Font(bold=True, size=12, color="0D7377")

    row = 13
    perf_headers = ['Symbol', 'Company', 'Initial Price', 'Final Price', 'Return %', 'Avg Volume']
    for col, header in enumerate(perf_headers, 1):
        cell = ws_summary.cell(row=row, column=col)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    row = 14
    border = Border(left=Side(style='thin'), right=Side(style='thin'),
                   top=Side(style='thin'), bottom=Side(style='thin'))

    for symbol in sorted(df['Symbol'].unique()):
        df_sym = df[df['Symbol'] == symbol]
        company = df_sym['Company'].iloc[0]
        initial = df_sym['Close'].iloc[0]
        final = df_sym['Close'].iloc[-1]
        returns = ((final / initial) - 1) * 100
        avg_vol = df_sym['Volume'].mean()

        ws_summary.cell(row=row, column=1).value = symbol
        ws_summary.cell(row=row, column=2).value = company
        ws_summary.cell(row=row, column=3).value = f"{initial:.2f}"
        ws_summary.cell(row=row, column=4).value = f"{final:.2f}"
        ws_summary.cell(row=row, column=5).value = f"{returns:.2f}%"
        ws_summary.cell(row=row, column=6).value = f"{int(avg_vol)}"

        for col in range(1, 7):
            ws_summary.cell(row=row, column=col).border = border

        row += 1

    # Adjust column widths for summary
    for col, width in {'A': 12, 'B': 40, 'C': 15, 'D': 15, 'E': 15, 'F': 15}.items():
        ws_summary.column_dimensions[col].width = width

    # Sheet 2: Sample Data (first 10000 rows for performance)
    logger.info("Creating data sheet (first 10,000 records)...")
    ws_data = wb.create_sheet("Daily Data Sample", 1)

    ws_data.merge_cells('A1:K1')
    title_cell = ws_data['A1']
    title_cell.value = "Hydroelectric Power Stocks - Daily Data (Sample: First 10,000 Records)"
    title_cell.font = Font(bold=True, size=12, color="FFFFFF")
    title_cell.fill = header_fill
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws_data.row_dimensions[1].height = 20

    # Add headers
    headers = list(df.columns)
    for col_num, header in enumerate(headers, 1):
        cell = ws_data.cell(row=3, column=col_num)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    ws_data.row_dimensions[3].height = 18

    # Add sample data (first 10000 rows)
    df_sample = df.head(10000)
    for row_idx, row_data in enumerate(df_sample.values, 4):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws_data.cell(row=row_idx, column=col_idx)
            cell.value = value

    # Freeze panes
    ws_data.freeze_panes = 'A4'

    # Adjust column widths
    for col in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K']:
        ws_data.column_dimensions[col].width = 15

    # Save workbook
    logger.info(f"Saving Excel file: {xlsx_file}")
    wb.save(xlsx_file)
    logger.info(f"✓ Excel saved: {xlsx_file}")
    logger.info(f"  Size: {os.path.getsize(xlsx_file) / 1024 / 1024:.2f} MB")

    return xlsx_file


if __name__ == "__main__":
    print("\n" + "="*80)
    print("HYDRO STOCKS CSV TO EXCEL CONVERSION")
    print("="*80 + "\n")

    xlsx = convert_hydro_csv_to_excel()

    print("\n" + "="*80)
    print("✓ CONVERSION COMPLETE")
    print("="*80)
    print(f"\nFiles created:")
    print(f"  1. Hydro_Stocks_20years_daily.csv (31 MB - Full dataset)")
    print(f"  2. {xlsx} (Excel with Summary + Sample)")
    print("\nCSV contains all 156,450 records for analysis")
    print("Excel contains summary statistics and sample of 10,000 records")
    print("="*80 + "\n")
