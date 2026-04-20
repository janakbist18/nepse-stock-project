"""
Export backtesting results to Excel with charts
"""

import pandas as pd
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, numbers
from openpyxl.utils import get_column_letter
import os

def create_excel_report(history_csv='backtest_portfolio_history.csv', output_file='Backtest_Report.xlsx'):
    """
    Create a comprehensive Excel report with charts and analysis
    """

    # Load data
    df_history = pd.read_csv(history_csv)

    with open('backtest_summary.json', 'r') as f:
        summary = json.load(f)

    # Create workbook
    wb = Workbook()

    # Sheet 1: Summary
    ws_summary = wb.active
    ws_summary.title = "Summary"

    # Title
    ws_summary['A1'] = "NEPSE 30 STOCK PORTFOLIO BACKTEST"
    ws_summary['A1'].font = Font(size=14, bold=True, color="FFFFFF")
    ws_summary['A1'].fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    ws_summary.merge_cells('A1:B1')

    # Summary data
    row = 3
    summary_items = [
        ('Initial Capital', f"Rs. {summary['initial_capital']:,.0f}"),
        ('Final Portfolio Value', f"Rs. {summary['final_value']:,.0f}"),
        ('Total Return (Rs.)', f"Rs. {summary['total_return']:,.0f}"),
        ('Total Return (%)', f"{summary['total_return_pct']:.2f}%"),
        ('Annualized Return', f"{summary['annualized_return_pct']:.2f}%"),
        ('Volatility (Annual)', f"{summary['volatility_pct']:.2f}%"),
        ('Max Drawdown', f"{summary['max_drawdown_pct']:.2f}%"),
        ('Total Trades', f"{int(summary['total_trades'])}"),
        ('Trading Days', f"{int(summary['trading_days'])}"),
        ('Duration (Years)', f"{summary['years']:.2f}"),
    ]

    for label, value in summary_items:
        ws_summary[f'A{row}'] = label
        ws_summary[f'B{row}'] = value

        if "%" in value or "Rs." in value:
            ws_summary[f'B{row}'].number_format = '@'

        ws_summary[f'A{row}'].font = Font(bold=True)
        ws_summary[f'A{row}'].fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")

        row += 1

    ws_summary.column_dimensions['A'].width = 25
    ws_summary.column_dimensions['B'].width = 25

    # Sheet 2: Daily History
    ws_history = wb.create_sheet("Daily History")

    # Headers
    headers = ['Date', 'Portfolio Value', 'Cash', 'Stock Value', 'Daily Return %', 'Cumulative Return %']
    for col, header in enumerate(headers, 1):
        cell = ws_history.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")

    # Data
    df_history['date'] = pd.to_datetime(df_history['date'])
    df_history = df_history.sort_values('date')
    df_history['daily_return_pct'] = df_history['portfolio_value'].pct_change() * 100

    initial_value = summary['initial_capital']
    for idx, row_data in df_history.iterrows():
        row = idx + 2

        ws_history.cell(row=row, column=1, value=row_data['date'].date())
        ws_history.cell(row=row, column=2, value=row_data['portfolio_value'])
        ws_history.cell(row=row, column=3, value=row_data['cash'])
        ws_history.cell(row=row, column=4, value=row_data['stock_value'])
        ws_history.cell(row=row, column=5, value=row_data['daily_return_pct'])

        cumulative_return = ((row_data['portfolio_value'] - initial_value) / initial_value) * 100
        ws_history.cell(row=row, column=6, value=cumulative_return)

        # Format numbers
        for col in [2, 3, 4]:
            ws_history.cell(row=row, column=col).number_format = '#,##0.00'
        for col in [5, 6]:
            ws_history.cell(row=row, column=col).number_format = '0.00'

    # Column widths
    ws_history.column_dimensions['A'].width = 12
    for col in range(2, 7):
        ws_history.column_dimensions[get_column_letter(col)].width = 18

    # Sheet 3: Statistics
    ws_stats = wb.create_sheet("Statistics")

    # Monthly returns
    df_history['year_month'] = df_history['date'].dt.to_period('M')
    monthly_returns = df_history.groupby('year_month').agg({
        'portfolio_value': 'last'
    }).reset_index()

    monthly_returns['monthly_return'] = monthly_returns['portfolio_value'].pct_change() * 100

    row = 1
    ws_stats['A1'] = "Month"
    ws_stats['B1'] = "Portfolio Value"
    ws_stats['C1'] = "Monthly Return %"

    for col in ['A', 'B', 'C']:
        ws_stats[f'{col}1'].font = Font(bold=True, color="FFFFFF")
        ws_stats[f'{col}1'].fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")

    for idx, data in monthly_returns.iterrows():
        row = idx + 2
        ws_stats[f'A{row}'] = str(data['year_month'])
        ws_stats[f'B{row}'] = data['portfolio_value']
        ws_stats[f'C{row}'] = data['monthly_return']

        ws_stats[f'B{row}'].number_format = '#,##0.00'
        ws_stats[f'C{row}'].number_format = '0.00'

    # Column widths
    ws_stats.column_dimensions['A'].width = 15
    ws_stats.column_dimensions['B'].width = 20
    ws_stats.column_dimensions['C'].width = 18

    # Save
    wb.save(output_file)
    print(f"\n✅ Excel report saved: {output_file}")
    print(f"   - Summary sheet with key metrics")
    print(f"   - Daily History with portfolio tracking")
    print(f"   - Statistics with monthly returns")


if __name__ == "__main__":
    create_excel_report()
