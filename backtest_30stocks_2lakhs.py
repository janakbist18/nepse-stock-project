"""
Nepal Stock Portfolio Backtesting System (2012-2026)
Simulates trading 30 stocks with Rs. 2,00,000 initial capital
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class NepalStockBacktest:
    def __init__(self, initial_capital=200000, csv_dir=None):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.csv_dir = csv_dir or r"c:\Users\ACER\Downloads\nepse_pipeline_project\nepse_pipeline_project"
        self.stocks_data = {}
        self.portfolio = {}
        self.portfolio_history = []
        self.trades = []

        # 30 stocks to include
        self.stock_symbols = [
            'ADBL', 'AHPC', 'ANNAPURNA', 'BBC', 'BHPC', 'CFCL', 'CHILIME', 'CIT',
            'DISHHOME', 'GUHESWORI', 'HRL', 'JANAKI', 'LUMBINI', 'MARSYANGDI',
            'NABIL', 'NATIONAL', 'NDL', 'NIB', 'NIBL', 'NMB', 'PARBHU', 'PPLD',
            'PREMIER', 'RASTRIYA', 'SANIMA', 'SARBTM', 'SHIVAM', 'SOLTI', 'SUNRISE'
        ]

    def load_stock_data(self):
        """Load all stock CSV files"""
        logger.info(f"Loading {len(self.stock_symbols)} stock files...")

        for symbol in self.stock_symbols:
            try:
                # Try both 20years and 14years naming
                file_14years = Path(self.csv_dir) / f"{symbol}_14years_daily.csv"
                file_20years = Path(self.csv_dir) / f"{symbol}_20years_daily.csv"

                file_path = file_14years if file_14years.exists() else file_20years

                if file_path.exists():
                    df = pd.read_csv(file_path)
                    df['Date'] = pd.to_datetime(df['Date'])
                    df = df.sort_values('Date').reset_index(drop=True)
                    self.stocks_data[symbol] = df
                    logger.info(f"  ✓ Loaded {symbol}: {len(df)} records")
                else:
                    logger.warning(f"  ✗ File not found for {symbol}")

            except Exception as e:
                logger.error(f"  ✗ Error loading {symbol}: {str(e)}")

        logger.info(f"Successfully loaded {len(self.stocks_data)} stocks")
        return len(self.stocks_data)

    def equal_weight_allocation(self):
        """Allocate capital equally to all 30 stocks"""
        logger.info("\nAllocating capital equally to 30 stocks...")

        capital_per_stock = self.initial_capital / len(self.stock_symbols)
        allocation = {}

        for symbol in self.stock_symbols:
            if symbol in self.stocks_data:
                df = self.stocks_data[symbol]
                first_date = df['Date'].min()
                first_price = df.iloc[0]['Close']
                shares = capital_per_stock / first_price

                allocation[symbol] = {
                    'capital_allocated': capital_per_stock,
                    'initial_price': first_price,
                    'shares': shares,
                    'first_date': first_date
                }

                logger.info(f"  {symbol}: Rs {capital_per_stock:,.0f} → {shares:.2f} shares @ Rs {first_price:.2f}")

        return allocation

    def run_backtest(self, strategy='buy_and_hold'):
        """Run backtest with buy and hold strategy"""
        logger.info("\n" + "="*100)
        logger.info("Running Backtest: BUY AND HOLD STRATEGY (2012-2026)")
        logger.info("="*100)

        # Get allocation
        allocation = self.equal_weight_allocation()

        # Initialize portfolio
        for symbol in allocation:
            self.portfolio[symbol] = {
                'shares': allocation[symbol]['shares'],
                'initial_cost': allocation[symbol]['capital_allocated'],
                'initial_price': allocation[symbol]['initial_price'],
                'current_price': allocation[symbol]['initial_price'],
                'current_value': allocation[symbol]['capital_allocated']
            }

        # Get all unique dates from all stocks
        all_dates = set()
        for symbol in self.stocks_data:
            dates = self.stocks_data[symbol]['Date'].unique()
            all_dates.update(dates)

        all_dates = sorted(list(all_dates))
        logger.info(f"Processing {len(all_dates)} trading days from {all_dates[0].date()} to {all_dates[-1].date()}")

        # Simulate day by day
        for date in all_dates:
            portfolio_value = 0
            day_data = {}

            for symbol in self.stocks_data:
                df = self.stocks_data[symbol]
                day_record = df[df['Date'] == date]

                if len(day_record) > 0:
                    close_price = day_record.iloc[0]['Close']
                    shares = self.portfolio[symbol]['shares']
                    value = shares * close_price

                    self.portfolio[symbol]['current_price'] = close_price
                    self.portfolio[symbol]['current_value'] = value
                    day_data[symbol] = {
                        'price': close_price,
                        'value': value
                    }
                    portfolio_value += value

            # Record portfolio history
            if portfolio_value > 0:
                total_invested = sum([p['initial_cost'] for p in self.portfolio.values()])
                profit_loss = portfolio_value - total_invested
                profit_loss_pct = (profit_loss / total_invested * 100) if total_invested > 0 else 0

                self.portfolio_history.append({
                    'Date': date,
                    'Portfolio_Value': portfolio_value,
                    'Total_Invested': total_invested,
                    'Profit_Loss': profit_loss,
                    'Profit_Loss_Pct': profit_loss_pct,
                    'Num_Holdings': len([s for s in self.portfolio if self.portfolio[s]['shares'] > 0])
                })

        logger.info(f"Backtest completed with {len(self.portfolio_history)} daily snapshots")

    def generate_reports(self):
        """Generate performance reports"""
        logger.info("\n" + "="*100)
        logger.info("PERFORMANCE SUMMARY")
        logger.info("="*100)

        history_df = pd.DataFrame(self.portfolio_history)

        if len(history_df) > 0:
            final_value = history_df.iloc[-1]['Portfolio_Value']
            total_return = final_value - self.initial_capital
            total_return_pct = (total_return / self.initial_capital) * 100

            # Calculate CAGR
            num_years = (history_df.iloc[-1]['Date'] - history_df.iloc[0]['Date']).days / 365.25
            if num_years > 0:
                cagr = ((final_value / self.initial_capital) ** (1/num_years) - 1) * 100
            else:
                cagr = 0

            # Find maximum and minimum values
            max_value = history_df['Portfolio_Value'].max()
            min_value = history_df['Portfolio_Value'].min()
            max_drawdown_pct = ((min_value - max_value) / max_value) * 100

            logger.info(f"\nInitial Capital:        Rs {self.initial_capital:,.0f}")
            logger.info(f"Final Value:            Rs {final_value:,.0f}")
            logger.info(f"Total Profit/Loss:      Rs {total_return:,.0f}")
            logger.info(f"Total Return:           {total_return_pct:.2f}%")
            logger.info(f"CAGR (14 years):        {cagr:.2f}%")
            logger.info(f"Best Value:             Rs {max_value:,.0f}")
            logger.info(f"Worst Value:            Rs {min_value:,.0f}")
            logger.info(f"Maximum Drawdown:       {max_drawdown_pct:.2f}%")
            logger.info(f"Trading Period:         {history_df.iloc[0]['Date'].date()} to {history_df.iloc[-1]['Date'].date()}")
            logger.info(f"Total Days:             {len(history_df)}")

            return {
                'initial_capital': self.initial_capital,
                'final_value': final_value,
                'total_return': total_return,
                'total_return_pct': total_return_pct,
                'cagr': cagr,
                'max_value': max_value,
                'min_value': min_value,
                'max_drawdown_pct': max_drawdown_pct,
                'num_days': len(history_df)
            }

    def generate_final_portfolio(self):
        """Generate final portfolio composition"""
        final_portfolio = []

        for symbol in self.portfolio:
            p = self.portfolio[symbol]
            final_portfolio.append({
                'Symbol': symbol,
                'Shares': p['shares'],
                'Initial_Price': p['initial_price'],
                'Current_Price': p['current_price'],
                'Initial_Cost': p['initial_cost'],
                'Current_Value': p['current_value'],
                'Profit_Loss': p['current_value'] - p['initial_cost'],
                'Return_Pct': ((p['current_value'] - p['initial_cost']) / p['initial_cost'] * 100) if p['initial_cost'] > 0 else 0
            })

        final_portfolio_df = pd.DataFrame(final_portfolio)
        final_portfolio_df = final_portfolio_df.sort_values('Current_Value', ascending=False)

        return final_portfolio_df

    def export_results(self):
        """Export results to Excel and CSV"""
        output_dir = Path(self.csv_dir)

        logger.info("\n" + "="*100)
        logger.info("EXPORTING RESULTS")
        logger.info("="*100)

        # Portfolio history
        history_df = pd.DataFrame(self.portfolio_history)
        history_csv = output_dir / "backtest_portfolio_history.csv"
        history_df.to_csv(history_csv, index=False)
        logger.info(f"✓ Portfolio history: {history_csv.name}")

        # Final portfolio
        final_portfolio_df = self.generate_final_portfolio()
        portfolio_csv = output_dir / "backtest_final_portfolio.csv"
        final_portfolio_df.to_csv(portfolio_csv, index=False)
        logger.info(f"✓ Final portfolio: {portfolio_csv.name}")

        # Summary stats
        summary = self.generate_reports()
        summary_df = pd.DataFrame([summary])
        summary_csv = output_dir / "backtest_summary.csv"
        summary_df.to_csv(summary_csv, index=False)
        logger.info(f"✓ Summary stats: {summary_csv.name}")

        # Excel file with multiple sheets
        excel_file = output_dir / "Nepal_Stock_Backtest_14Years.xlsx"
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            history_df.to_excel(writer, sheet_name='Portfolio History', index=False)
            final_portfolio_df.to_excel(writer, sheet_name='Final Portfolio', index=False)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)

            # Add performance metrics sheet
            metrics_df = pd.DataFrame({
                'Metric': ['Initial Capital', 'Final Value', 'Total Return (Rs)', 'Total Return (%)',
                          'CAGR', 'Max Value', 'Min Value', 'Max Drawdown', 'Trading Days'],
                'Value': [f"Rs {summary['initial_capital']:,.0f}",
                         f"Rs {summary['final_value']:,.0f}",
                         f"Rs {summary['total_return']:,.0f}",
                         f"{summary['total_return_pct']:.2f}%",
                         f"{summary['cagr']:.2f}%",
                         f"Rs {summary['max_value']:,.0f}",
                         f"Rs {summary['min_value']:,.0f}",
                         f"{summary['max_drawdown_pct']:.2f}%",
                         f"{summary['num_days']}"]
            })
            metrics_df.to_excel(writer, sheet_name='Metrics', index=False)

        logger.info(f"✓ Excel workbook: {excel_file.name}")

        logger.info("\n" + "="*100)
        logger.info(f"All files exported to: {output_dir}")
        logger.info("="*100)

def main():
    """Main execution"""
    logger.info("\n" + "="*100)
    logger.info("NEPAL STOCK PORTFOLIO BACKTESTER (2012-2026)")
    logger.info("Initial Capital: Rs 2,00,000 | Stocks: 30 | Strategy: Buy & Hold")
    logger.info("="*100)

    # Create backtest instance
    backtest = NepalStockBacktest(initial_capital=200000)

    # Load data
    num_loaded = backtest.load_stock_data()

    if num_loaded > 0:
        # Run backtest
        backtest.run_backtest()

        # Generate reports and export
        backtest.export_results()

        logger.info("\n✓ Backtest completed successfully!")
    else:
        logger.error("No stock data files found. Please ensure CSV files are in the correct directory.")

if __name__ == "__main__":
    main()
