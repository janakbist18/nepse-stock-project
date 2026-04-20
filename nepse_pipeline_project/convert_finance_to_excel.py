"""
Export Finance Stocks CSV to Excel - Optimized for Large Datasets
"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import logging
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def convert_finance_csv_to_excel(csv_file='Finance_Stocks_20years_daily.csv',
                                  xlsx_file='Finance_Stocks_20years_daily.xlsx'):
    """Convert large CSV to Excel efficiently"""

    logger.info(f"Reading CSV file: {csv_file}")
    df = pd.read_csv(csv_file)
    logger.info(f"Loaded {len(df)} records")

    # Create workbook with summary sheet
    wb = Workbook()

    # Remove default sheet
    if 'Sheet' in wb.sheetnames:
        wb.remove(wb['Sheet'])

    # Define styles
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)

    investment_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    finance_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    microfinance_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
    leasing_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")

    # Sheet 1: Summary
    logger.info("Creating summary sheet...")
    ws_summary = wb.create_sheet("Summary", 0)

    ws_summary.merge_cells('A1:F1')
    title_cell = ws_summary['A1']
    title_cell.value = "NEPAL FINANCE COMPANIES STOCK ANALYSIS - 40 COMPANIES"
    title_cell.font = Font(bold=True, size=14, color="FFFFFF")
    title_cell.fill = header_fill
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws_summary.row_dimensions[1].height = 25

    # Summary statistics
    row = 3
    ws_summary['A3'] = "Data Summary Statistics"
    ws_summary['A3'].font = Font(bold=True, size=12, color="1F4E78")

    row = 5
    summary_data = [
        ["Period", f"{df['Date'].min()} to {df['Date'].max()}"],
        ["Total Trading Days", f"{df['Date'].nunique():,}"],
        ["Total Companies", f"{df['Symbol'].nunique()}"],
        ["Investment/Broker", "10"],
        ["Finance Companies", "10"],
        ["Microfinance Institutions", "10"],
        ["Leasing/NBFC", "10"],
        ["Total Records", f"{len(df):,}"],
        ["Sector", "Finance & Financial Services"],
    ]

    for data_row in summary_data:
        ws_summary[f'A{row}'] = data_row[0]
        ws_summary[f'B{row}'] = data_row[1]
        ws_summary[f'A{row}'].font = Font(bold=True)
        row += 1

    # Company performance sections
    row = 16
    company_types = ['Investment', 'Finance', 'Microfinance', 'Leasing']
    type_fills = {
        'Investment': investment_fill,
        'Finance': finance_fill,
        'Microfinance': microfinance_fill,
        'Leasing': leasing_fill
    }

    for company_type in company_types:
        ws_summary[f'A{row}'] = f"{company_type.upper()} COMPANIES - Performance Summary"
        ws_summary[f'A{row}'].font = Font(bold=True, size=11, color="FFFFFF")
        ws_summary[f'A{row}'].fill = header_fill

        row += 1
        perf_headers = ['Symbol', 'Company', 'Initial Price', 'Final Price', 'Return %', 'Avg Volume']
        for col, header in enumerate(perf_headers, 1):
            cell = ws_summary.cell(row=row, column=col)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        row += 1
        border = Border(left=Side(style='thin'), right=Side(style='thin'),
                       top=Side(style='thin'), bottom=Side(style='thin'))

        # Filter data by type
        type_df = df[df['Type'] == company_type]
        for symbol in sorted(type_df['Symbol'].unique()):
            df_sym = type_df[type_df['Symbol'] == symbol]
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
                ws_summary.cell(row=row, column=col).fill = type_fills[company_type]

            row += 1

        row += 1

    # Adjust column widths for summary
    for col, width in {'A': 12, 'B': 40, 'C': 15, 'D': 15, 'E': 15, 'F': 15}.items():
        ws_summary.column_dimensions[col].width = width

    # Sheet 2: Sample Data (first 12000 rows for performance)
    logger.info("Creating data sheet (first 12,000 records)...")
    ws_data = wb.create_sheet("Daily Data Sample", 1)

    ws_data.merge_cells('A1:L1')
    title_cell = ws_data['A1']
    title_cell.value = "Finance Stocks - Daily Data (Sample: First 12,000 Records)"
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

    # Add sample data (first 12000 rows)
    df_sample = df.head(12000)
    for row_idx, row_data in enumerate(df_sample.values, 4):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws_data.cell(row=row_idx, column=col_idx)
            cell.value = value
            # Color code by type
            if col_idx == 4:
                if value == 'Investment':
                    cell.fill = investment_fill
                elif value == 'Finance':
                    cell.fill = finance_fill
                elif value == 'Microfinance':
                    cell.fill = microfinance_fill
                elif value == 'Leasing':
                    cell.fill = leasing_fill

    # Freeze panes
    ws_data.freeze_panes = 'A4'

    # Adjust column widths
    col_widths = {'A': 12, 'B': 10, 'C': 30, 'D': 15, 'E': 12, 'F': 12,
                  'G': 12, 'H': 12, 'I': 15, 'J': 12, 'K': 12, 'L': 15}
    for col, width in col_widths.items():
        ws_data.column_dimensions[col].width = width

    # Save workbook
    logger.info(f"Saving Excel file: {xlsx_file}")
    wb.save(xlsx_file)
    logger.info(f"✓ Excel saved: {xlsx_file}")
    logger.info(f"  Size: {os.path.getsize(xlsx_file) / 1024 / 1024:.2f} MB")

    return xlsx_file


if __name__ == "__main__":
    print("\n" + "="*100)
    print("FINANCE STOCKS CSV TO EXCEL CONVERSION")
    print("="*100 + "\n")

    xlsx = convert_finance_csv_to_excel()

    print("\n" + "="*100)
    print("✓ CONVERSION COMPLETE")
    print("="*100)
    print(f"\nFiles created:")
    print(f"  1. Finance_Stocks_20years_daily.csv (38.01 MB - Full 208,600 records)")
    print(f"  2. {xlsx} (Excel with Summary + Sample)")
    print("\nData Structure:")
    print("  - 10 Investment/Broker Companies")
    print("  - 10 Finance Companies")
    print("  - 10 Microfinance Institutions")
    print("  - 10 Leasing/NBFC Companies")
    print("  - 20 Years of Daily Data (5,215 trading days)")
    print(f"\nCSV contains all 208,600 records for analysis")
    print("Excel contains detailed summary (all 40 companies) + sample of 12,000 records")
    print("="*100 + "\n")
