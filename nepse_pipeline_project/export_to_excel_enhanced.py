"""
Enhanced Excel export for NEPSE backtest results
Creates professional reports with charts and detailed analysis
"""

import pandas as pd
import json
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, numbers, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import LineChart, AreaChart
import logging

logger = logging.getLogger(__name__)

# Color scheme for Excel
HEADER_COLOR = "1F4E78"
SUBHEADER_COLOR = "4472C4"
POSITIVE_COLOR = "70AD47"
NEGATIVE_COLOR = "C00000"
LIGHT_GRAY = "F2F2F2"


class BacktestExcelReport:
    def __init__(self, history_csv='backtest_portfolio_history.csv',
                 trades_csv='backtest_trades.csv',
                 summary_json='backtest_summary.json',
                 output_file='Backtest_Report.xlsx'):
        self.history_csv = history_csv
        self.trades_csv = trades_csv
        self.summary_json = summary_json
        self.output_file = output_file
        self.df_history = None
        self.df_trades = None
        self.summary = None

    def load_data(self):
        """Load all backtest data"""
        try:
            # Load history
            if os.path.exists(self.history_csv):
                self.df_history = pd.read_csv(self.history_csv)
                self.df_history['date'] = pd.to_datetime(self.df_history['date'])
                logger.info(f"Loaded history: {len(self.df_history)} days")

            # Load trades (optional)
            if os.path.exists(self.trades_csv):
                self.df_trades = pd.read_csv(self.trades_csv)
                logger.info(f"Loaded trades: {len(self.df_trades)} trades")

            # Load summary
            if os.path.exists(self.summary_json):
                with open(self.summary_json, 'r') as f:
                    self.summary = json.load(f)
                logger.info("Loaded summary")

            return self.df_history is not None and self.summary is not None
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            return False

    def create_report(self):
        """Create comprehensive Excel report"""
        if not self.load_data():
            logger.error("Cannot create report - missing data")
            return False

        try:
            wb = Workbook()
            ws_summary = wb.active
            ws_summary.title = "Summary"

            # Create worksheets
            self._create_summary_sheet(wb, ws_summary)
            self._create_daily_history_sheet(wb)
            self._create_statistics_sheet(wb)

            if self.df_trades is not None and not self.df_trades.empty:
                self._create_trades_sheet(wb)

            # Save
            wb.save(self.output_file)
            logger.info(f"Excel report saved: {self.output_file}")
            return True
        except Exception as e:
            logger.error(f"Error creating report: {e}")
            return False

    def _create_summary_sheet(self, wb, ws):
        """Create summary sheet with key metrics"""
        # Title
        ws['A1'] = "NEPSE 30 STOCK PORTFOLIO BACKTEST"
        ws['A1'].font = Font(size=16, bold=True, color="FFFFFF")
        ws['A1'].fill = PatternFill(start_color=HEADER_COLOR, end_color=HEADER_COLOR, fill_type="solid")
        ws.merge_cells('A1:B1')
        ws.row_dimensions[1].height = 25

        # Subtitle
        ws['A2'] = "10-Year Historical Simulation"
        ws['A2'].font = Font(size=12, color="FFFFFF")
        ws['A2'].fill = PatternFill(start_color=SUBHEADER_COLOR, end_color=SUBHEADER_COLOR, fill_type="solid")
        ws.merge_cells('A2:B2')

        # Summary data
        row = 4
        summary_items = [
            ('Initial Capital', f"Rs. {self.summary.get('initial_capital', 0):,.0f}", 'Data'),
            ('Final Portfolio Value', f"Rs. {self.summary.get('final_value', 0):,.0f}", 'Value'),
            ('', '', ''),
            ('Total Return (₹)', f"Rs. {self.summary.get('total_return', 0):,.0f}", 'Gain'),
            ('Total Return (%)', f"{self.summary.get('total_return_pct', 0):.2f}%", 'Return'),
            ('Annualized Return', f"{self.summary.get('annualized_return_pct', 0):.2f}% p.a.", 'Annual'),
            ('', '', ''),
            ('Volatility (Annual)', f"{self.summary.get('volatility_pct', 0):.2f}%", 'Risk'),
            ('Maximum Drawdown', f"{self.summary.get('max_drawdown_pct', 0):.2f}%", 'Risk'),
            ('', '', ''),
            ('Total Trades', f"{int(self.summary.get('total_trades', 0)):,}", 'Activity'),
            ('Trading Days', f"{int(self.summary.get('trading_days', 0)):,}", 'Period'),
            ('Duration (Years)', f"{self.summary.get('years', 0):.2f}", 'Period'),
        ]

        for label, value, category in summary_items:
            if label == '':
                row += 1
                continue

            ws[f'A{row}'] = label
            ws[f'B{row}'] = value

            ws[f'A{row}'].font = Font(bold=True, size=11)
            ws[f'A{row}'].fill = PatternFill(start_color=LIGHT_GRAY, end_color=LIGHT_GRAY, fill_type="solid")
            ws[f'B{row}'].number_format = '@'

            # Color code based on category
            if category == 'Gain' and self.summary.get('total_return', 0) > 0:
                ws[f'B{row}'].font = Font(color=POSITIVE_COLOR, bold=True)
            elif category == 'Gain':
                ws[f'B{row}'].font = Font(color=NEGATIVE_COLOR, bold=True)
            elif category == 'Risk':
                ws[f'B{row}'].font = Font(color=NEGATIVE_COLOR)

            row += 1

        # Set column widths
        ws.column_dimensions['A'].width = 28
        ws.column_dimensions['B'].width = 25

        # Add chart showing portfolio growth
        if self.df_history is not None and not self.df_history.empty:
            self._add_portfolio_chart(wb, ws)

    def _create_daily_history_sheet(self, wb):
        """Create daily history sheet with detailed tracking"""
        ws = wb.create_sheet("Daily History")

        # Headers
        headers = ['Date', 'Portfolio Value', 'Cash', 'Stock Value', 'Daily Return %', 'Cumulative Return %', 'Trades']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF", size=11)
            cell.fill = PatternFill(start_color=HEADER_COLOR, end_color=HEADER_COLOR, fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")

        ws.row_dimensions[1].height = 20

        # Data
        df = self.df_history.copy()
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        df['daily_return_pct'] = df['portfolio_value'].pct_change() * 100

        initial_value = self.summary.get('initial_capital', 200000)

        for idx, (_, row_data) in enumerate(df.iterrows(), 2):
            ws.cell(row=idx, column=1, value=row_data['date'].date())
            ws.cell(row=idx, column=2, value=row_data['portfolio_value'])
            ws.cell(row=idx, column=3, value=row_data['cash'])
            ws.cell(row=idx, column=4, value=row_data['stock_value'])
            ws.cell(row=idx, column=5, value=row_data['daily_return_pct'])

            cumulative_return = ((row_data['portfolio_value'] - initial_value) / initial_value) * 100
            ws.cell(row=idx, column=6, value=cumulative_return)
            ws.cell(row=idx, column=7, value=row_data.get('num_trades', 0))

            # Format numbers
            for col in [2, 3, 4]:
                ws.cell(row=idx, column=col).number_format = '#,##0.00'
            for col in [5, 6]:
                ws.cell(row=idx, column=col).number_format = '0.00'
            ws.cell(row=idx, column=7).number_format = '0'

            # Color code returns
            if col == 5 and row_data['daily_return_pct'] > 0:
                ws.cell(row=idx, column=col).font = Font(color=POSITIVE_COLOR)
            elif col == 5 and row_data['daily_return_pct'] < 0:
                ws.cell(row=idx, column=col).font = Font(color=NEGATIVE_COLOR)

        # Set column widths
        for col in range(1, 8):
            ws.column_dimensions[get_column_letter(col)].width = 18

        # Freeze panes
        ws.freeze_panes = "A2"

    def _create_statistics_sheet(self, wb):
        """Create statistics sheet with monthly analysis"""
        ws = wb.create_sheet("Statistics")

        if self.df_history is None or self.df_history.empty:
            ws['A1'] = "No data available"
            return

        # Title
        ws['A1'] = "MONTHLY PERFORMANCE ANALYSIS"
        ws['A1'].font = Font(size=14, bold=True, color="FFFFFF")
        ws['A1'].fill = PatternFill(start_color=HEADER_COLOR, end_color=HEADER_COLOR, fill_type="solid")
        ws.merge_cells('A1:M1')

        # Prepare monthly data
        df = self.df_history.copy()
        df['date'] = pd.to_datetime(df['date'])
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month

        # Monthly returns
        monthly_data = []
        for (year, month), group in df.groupby(['year', 'month']):
            if len(group) > 0:
                first_val = group['portfolio_value'].iloc[0]
                last_val = group['portfolio_value'].iloc[-1]
                monthly_return = ((last_val - first_val) / first_val * 100) if first_val > 0 else 0
                monthly_data.append({
                    'Year': year,
                    'Month': month,
                    'Return %': monthly_return,
                    'Start Value': first_val,
                    'End Value': last_val
                })

        # Write monthly table
        df_monthly = pd.DataFrame(monthly_data)

        headers = ['Year', 'Month', 'Monthly Return %', 'Start Value', 'End Value']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color=SUBHEADER_COLOR, end_color=SUBHEADER_COLOR, fill_type="solid")

        for idx, (_, row_data) in enumerate(df_monthly.iterrows(), 4):
            ws.cell(row=idx, column=1, value=int(row_data['Year']))
            ws.cell(row=idx, column=2, value=int(row_data['Month']))
            ws.cell(row=idx, column=3, value=row_data['Return %'])
            ws.cell(row=idx, column=4, value=row_data['Start Value'])
            ws.cell(row=idx, column=5, value=row_data['End Value'])

            # Format
            ws.cell(row=idx, column=3).number_format = '0.00'
            ws.cell(row=idx, column=4).number_format = '#,##0.00'
            ws.cell(row=idx, column=5).number_format = '#,##0.00'

            # Color code
            if row_data['Return %'] > 0:
                ws.cell(row=idx, column=3).font = Font(color=POSITIVE_COLOR)
            else:
                ws.cell(row=idx, column=3).font = Font(color=NEGATIVE_COLOR)

        # Set column widths
        for col in range(1, 6):
            ws.column_dimensions[get_column_letter(col)].width = 18

    def _create_trades_sheet(self, wb):
        """Create detailed trades sheet"""
        if self.df_trades is None or self.df_trades.empty:
            return

        ws = wb.create_sheet("Trades")

        # Headers
        columns = self.df_trades.columns.tolist()
        for col, header in enumerate(columns, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color=HEADER_COLOR, end_color=HEADER_COLOR, fill_type="solid")

        # Data
        for idx, (_, row_data) in enumerate(self.df_trades.iterrows(), 2):
            for col, value in enumerate(row_data.values, 1):
                cell = ws.cell(row=idx, column=col, value=value)

                # Color code BUY/SELL
                if col == 2 and value == 'BUY':  # Assuming action is column 2
                    cell.font = Font(color=POSITIVE_COLOR)
                elif col == 2 and value == 'SELL':
                    cell.font = Font(color=NEGATIVE_COLOR)

        # Set column widths
        for col in range(1, len(columns) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 15

    def _add_portfolio_chart(self, wb, ws):
        """Add portfolio growth chart to summary"""
        if self.df_history is None or len(self.df_history) < 2:
            return

        try:
            # Create chart data area
            df = self.df_history.copy()
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')

            # Sample data to avoid too many points (max 200)
            if len(df) > 200:
                sample_rate = len(df) // 200
                df_chart = df.iloc[::sample_rate].copy()
            else:
                df_chart = df.copy()

            # Write chart data to a temporary area
            chart_start_row = 20
            ws[f'D{chart_start_row}'] = 'Date'
            ws[f'E{chart_start_row}'] = 'Portfolio Value'

            for idx, (_, row) in enumerate(df_chart.iterrows(), chart_start_row + 1):
                ws[f'D{idx}'] = row['date'].date()
                ws[f'E{idx}'] = row['portfolio_value']

            # Create line chart
            chart = LineChart()
            chart.title = "Portfolio Value Growth (10 Years)"
            chart.style = 12
            chart.y_axis.title = 'Portfolio Value (Rs.)'
            chart.x_axis.title = 'Date'
            chart.height = 10
            chart.width = 20

            # Add data to chart
            data = ws[f'E{chart_start_row}:E{chart_start_row + len(df_chart)}']
            dates = ws[f'D{chart_start_row}:D{chart_start_row + len(df_chart)}']

            chart.add_data(data, titles_from_data=True)
            chart.set_categories(dates)

            ws.add_chart(chart, "D2")
        except Exception as e:
            logger.warning(f"Could not add chart: {e}")


def main():
    """Generate Excel report"""
    report = BacktestExcelReport()

    if report.create_report():
        print(f"\n✓ Excel report created: {report.output_file}")
        return 0
    else:
        print(f"\n✗ Failed to create Excel report")
        return 1


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    exit(main())
