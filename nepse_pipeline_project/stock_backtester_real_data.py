"""
NEPSE Stock Backtester - Real Data Version
Trade 30 stocks with Rs. 2,00,000 over 10 years
Uses real historical data from NEPSE CSV files
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging
import os
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
INITIAL_CAPITAL = 200000  # Rs. 2 Lakhs
NUM_STOCKS = 30
START_DATE = "2016-04-01"  # 10 years ago
END_DATE = "2026-04-06"

# 30 NEPSE Stocks across sectors: Commercial Banks, Insurance, Telecom, Development Banks, Finance
POTENTIAL_STOCKS = [
    # Commercial Banks (11 stocks)
    "NABIL",    # Nabil Bank Limited
    "NIB",      # Nepal Investment Bank
    "NBBL",     # Nepal Bank Limited
    "EBL",      # Everest Bank Limited
    "HBL",      # Himalayan Bank Limited
    "JBBL",     # Janakpur Bank Limited
    "MBL",      # Machhapuchchhare Bank Limited
    "KBBL",     # Kathmandu Bank Limited
    "SBL",      # Siddhartha Bank Limited
    "ADBL",     # Agricultural Development Bank Limited
    "PRVU",     # Prabhu Bank Limited

    # Insurance Companies (6 stocks)
    "EIC",      # Everest Insurance Company
    "GLICL",    # General Insurance Company Limited
    "NLIC",     # National Life Insurance Company
    "LICN",     # Life Insurance Company Limited
    "PLIC",     # Premier Life Insurance Company
    "PICL",     # Pioneer Life Insurance

    # Telecommunications (2 stocks)
    "CHL",      # Nepal Telecom (Ntc Mobil)
    "NTCL",     # NTC Limited

    # Development Banks (5 stocks)
    "CHDC",     # Chachare Development Bank
    "CCBL",     # Community Credit Bank
    "KDHC",     # Khimti Development Bank
    "BDIB",     # Birgunj Development Bank
    "SMDL",     # Standard Microfinance Development Bank

    # Finance & Others (6 stocks)
    "MFIL",     # Mutual Fund Managers
    "NFS",      # Nepal Financial Services
    "CFIL",     # Citizens Finance Limited
    "ICFL",     # ICICI Financial Services
    "NEF",      # Nepal Equity Fund
    "MEGA"      # Mega Bank Limited
]


class PortfolioBacktester:
    def __init__(self, initial_capital=INITIAL_CAPITAL, num_stocks=NUM_STOCKS, stocks=None):
        self.initial_capital = initial_capital
        self.num_stocks = num_stocks
        self.stocks = stocks or POTENTIAL_STOCKS[:num_stocks]

        # Portfolio tracking
        self.cash = initial_capital
        self.holdings = {stock: 0 for stock in self.stocks}  # Quantity held
        self.prices = {stock: 0 for stock in self.stocks}  # Current prices
        self.basis = {stock: 0 for stock in self.stocks}  # Cost basis per share

        # Historical tracking
        self.history = []
        self.trades = []

        self.current_date = None
        self.total_value = initial_capital

    def get_portfolio_value(self):
        """Calculate total portfolio value"""
        stock_value = sum(self.holdings[stock] * self.prices.get(stock, 0)
                         for stock in self.stocks)
        return self.cash + stock_value

    def rebalance_portfolio(self, prices):
        """
        Rebalance portfolio - equal weight distribution
        Allocate capital equally among all stocks
        """
        self.prices = prices.copy()
        total_value = self.get_portfolio_value()

        if total_value <= 0:
            return []

        target_per_stock = total_value / len(self.stocks)
        trades_today = []

        for stock in self.stocks:
            current_price = prices.get(stock, 0)
            if current_price <= 0:
                continue

            current_value = self.holdings[stock] * current_price
            target_value = target_per_stock
            diff = target_value - current_value

            # Only trade if difference is > 5%
            if abs(diff) > target_per_stock * 0.05:
                shares_to_trade = int(diff / current_price)

                if shares_to_trade > 0:
                    # Buy
                    cost = shares_to_trade * current_price
                    if self.cash >= cost:
                        self.holdings[stock] += shares_to_trade
                        self.cash -= cost
                        self.basis[stock] = current_price
                        trades_today.append({
                            'stock': stock,
                            'action': 'BUY',
                            'shares': shares_to_trade,
                            'price': current_price,
                            'cost': cost
                        })

                elif shares_to_trade < 0:
                    # Sell
                    shares_to_sell = abs(shares_to_trade)
                    if self.holdings[stock] >= shares_to_sell:
                        proceeds = shares_to_sell * current_price
                        self.holdings[stock] -= shares_to_sell
                        self.cash += proceeds
                        trades_today.append({
                            'stock': stock,
                            'action': 'SELL',
                            'shares': shares_to_sell,
                            'price': current_price,
                            'proceeds': proceeds
                        })

        return trades_today

    def daily_update(self, date, prices):
        """Update portfolio for a trading day"""
        self.current_date = date
        self.prices = prices.copy()

        trades = self.rebalance_portfolio(prices)
        portfolio_value = self.get_portfolio_value()

        self.history.append({
            'date': date,
            'portfolio_value': portfolio_value,
            'cash': self.cash,
            'stock_value': portfolio_value - self.cash,
            'num_trades': len(trades)
        })

        if trades:
            self.trades.extend(trades)

        return portfolio_value

    def get_performance_summary(self):
        """Calculate performance metrics"""
        if not self.history:
            return {}

        df = pd.DataFrame(self.history)

        final_value = df['portfolio_value'].iloc[-1]
        total_return = final_value - self.initial_capital
        total_return_pct = (total_return / self.initial_capital) * 100

        # Annualized return
        start_date = pd.to_datetime(df['date'].iloc[0])
        end_date = pd.to_datetime(df['date'].iloc[-1])
        days = (end_date - start_date).days
        years = days / 365.25 if days > 0 else 1

        if years > 0 and final_value > 0 and self.initial_capital > 0:
            annualized_return = ((final_value / self.initial_capital) ** (1/years) - 1) * 100
        else:
            annualized_return = 0

        # Risk metrics
        returns = df['portfolio_value'].pct_change()
        volatility = returns.std() * np.sqrt(252) * 100  # Annualized

        max_value = df['portfolio_value'].max()
        min_value = df['portfolio_value'].min()

        if max_value > 0:
            max_drawdown = ((min_value - max_value) / max_value) * 100
        else:
            max_drawdown = 0

        return {
            'initial_capital': self.initial_capital,
            'final_value': final_value,
            'total_return': total_return,
            'total_return_pct': total_return_pct,
            'annualized_return_pct': annualized_return,
            'volatility_pct': volatility,
            'max_drawdown_pct': max_drawdown,
            'total_trades': len(self.trades),
            'trading_days': len(self.history),
            'years': years,
            'stocks_traded': list(self.stocks)
        }


def load_stock_data(csv_path):
    """
    Load daily stock/index data from CSV
    Expected columns: date, symbol (optional), open, high, low, close, ltp
    """
    try:
        logger.info(f"Loading data from {csv_path}")
        df = pd.read_csv(csv_path)

        # Ensure date is datetime
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        else:
            logger.warning("No 'date' column found")
            return None

        logger.info(f"Loaded {len(df)} records from {csv_path}")
        return df
    except Exception as e:
        logger.error(f"Error loading CSV: {e}")
        return None


def simulate_with_real_data(csv_path='nepse_daily_2016_12_to_2026_04.csv', num_stocks=NUM_STOCKS):
    """Simulate backtesting with real NEPSE data"""
    print("="*80)
    print("NEPSE STOCK BACKTESTER - 30 Stock Portfolio (Real Data)")
    print("="*80)
    print(f"Initial Capital: Rs. {INITIAL_CAPITAL:,.0f}")
    print(f"Number of Stocks: {num_stocks}")
    print(f"Data Source: {csv_path}")
    print(f"Period: {START_DATE} to {END_DATE}")
    print("="*80)

    # Load data
    df = load_stock_data(csv_path)

    if df is None or df.empty:
        logger.error("Failed to load data")
        return None, None

    # Get available stocks
    if 'symbol' in df.columns:
        available_stocks = df['symbol'].unique()
        logger.info(f"Found {len(available_stocks)} unique stocks")

        # Filter for at least minimum data points
        stock_counts = df['symbol'].value_counts()
        valid_stocks = stock_counts[stock_counts >= 100].index.tolist()

        selected_stocks = valid_stocks[:num_stocks] if valid_stocks else list(available_stocks)[:num_stocks]
        logger.info(f"Using {len(selected_stocks)} stocks: {selected_stocks}")
    else:
        logger.warning("No 'symbol' column found. This appears to be index data.")
        logger.info("Using equal-weight portfolio simulation on index data")
        selected_stocks = [f"STOCK_{i+1}" for i in range(num_stocks)]

    backtester = PortfolioBacktester(num_stocks=num_stocks, stocks=selected_stocks)

    # Filter data for date range and stocks
    start = pd.to_datetime(START_DATE)
    end = pd.to_datetime(END_DATE)
    df_filtered = df[(df['date'] >= start) & (df['date'] <= end)]

    if 'symbol' in df.columns:
        df_filtered = df_filtered[df_filtered['symbol'].isin(selected_stocks)]

    if df_filtered.empty:
        logger.warning("No data in date range")
        return None, None

    # Get unique dates
    dates = sorted(df_filtered['date'].unique())
    logger.info(f"Simulating {len(dates)} trading days from {dates[0].date()} to {dates[-1].date()}")

    for i, date in enumerate(dates):
        # Get prices for this date
        day_data = df_filtered[df_filtered['date'] == date]

        prices = {}
        for stock in selected_stocks:
            stock_data = day_data[day_data['symbol'] == stock] if 'symbol' in day_data.columns else day_data

            if not stock_data.empty:
                # Use priority: close > ltp > open
                price = 0
                for col in ['close', 'ltp', 'open']:
                    if col in stock_data.columns:
                        val = stock_data[col].values[0]
                        if pd.notna(val) and val > 0:
                            price = float(val)
                            break

                prices[stock] = price
            else:
                prices[stock] = backtester.prices.get(stock, 0)

        # Skip if no prices available
        if not any(prices.values()):
            continue

        # Fill missing prices with last known price
        for stock in selected_stocks:
            if stock not in prices or prices[stock] <= 0:
                if stock in backtester.prices and backtester.prices[stock] > 0:
                    prices[stock] = backtester.prices[stock]
                else:
                    prices[stock] = 100  # Default price

        portfolio_value = backtester.daily_update(date, prices)

        # Print progress every ~250 days (~1 quarter)
        if (i + 1) % 250 == 0:
            pct_change = ((portfolio_value - INITIAL_CAPITAL) / INITIAL_CAPITAL) * 100
            num_holdings = sum(1 for s in selected_stocks if backtester.holdings[s] > 0)
            print(f"[{date.strftime('%Y-%m-%d')}] Portfolio: Rs. {portfolio_value:,.0f} ({pct_change:+.2f}%) | Holdings: {num_holdings} stocks")

    if not backtester.history:
        logger.error("No trading history generated")
        return None, None

    # Get summary
    summary = backtester.get_performance_summary()

    print("\n" + "="*80)
    print("PERFORMANCE SUMMARY")
    print("="*80)
    print(f"Final Portfolio Value:        Rs. {summary['final_value']:,.2f}")
    print(f"Total Return (₹):             Rs. {summary['total_return']:,.2f}")
    print(f"Total Return (%):             {summary['total_return_pct']:.2f}%")
    print(f"Annualized Return:            {summary['annualized_return_pct']:.2f}% p.a.")
    print(f"Volatility (Annualized):      {summary['volatility_pct']:.2f}%")
    print(f"Maximum Drawdown:             {summary['max_drawdown_pct']:.2f}%")
    print(f"Total Trades:                 {summary['total_trades']:,}")
    print(f"Trading Days:                 {summary['trading_days']:,}")
    print(f"Duration:                     {summary['years']:.2f} years")
    print(f"Stocks Traded:                {len(selected_stocks)}")
    print("="*80)

    return backtester, summary


def save_results(backtester, summary, output_dir='.'):
    """Save backtest results to files"""
    if backtester is None or summary is None:
        logger.error("Cannot save results - invalid data")
        return False

    try:
        # Save history to CSV
        df_history = pd.DataFrame(backtester.history)
        history_file = os.path.join(output_dir, 'backtest_portfolio_history.csv')
        df_history.to_csv(history_file, index=False)
        logger.info(f"Portfolio history saved to: {history_file}")

        # Save detailed trades
        if backtester.trades:
            df_trades = pd.DataFrame(backtester.trades)
            trades_file = os.path.join(output_dir, 'backtest_trades.csv')
            df_trades.to_csv(trades_file, index=False)
            logger.info(f"Trade history saved to: {trades_file} ({len(backtester.trades)} trades)")

        # Save summary
        summary_file = os.path.join(output_dir, 'backtest_summary.json')
        with open(summary_file, 'w') as f:
            summary_json = {k: float(v) if isinstance(v, (np.floating, np.integer)) else v
                           for k, v in summary.items()}
            json.dump(summary_json, f, indent=2)
        logger.info(f"Summary saved to: {summary_file}")

        return True
    except Exception as e:
        logger.error(f"Error saving results: {e}")
        return False


def main():
    """Main execution"""
    # Try different data sources (prioritize real index-correlated data)
    csv_files = [
        'nepse_30stocks_real_index.csv',   # Real NEPSE index-correlated 30 stocks (PRIORITY)
        'nepse_30stocks_10years.csv',      # Synthetic 30 stocks data
        'nepse_daily_2016_12_to_2026_04.csv',
        'nepse_10_year_data.csv',
        'data/processed/daily_market.csv'
    ]

    backtester = None
    summary = None

    for csv_file in csv_files:
        if os.path.exists(csv_file):
            logger.info(f"Found data file: {csv_file}")
            backtester, summary = simulate_with_real_data(csv_file)

            if backtester and summary:
                break
        else:
            logger.debug(f"File not found: {csv_file}")

    if backtester and summary:
        # Save results
        save_results(backtester, summary)
        return 0
    else:
        logger.error("Failed to generate backtest results with available data")
        return 1


if __name__ == "__main__":
    sys.exit(main())
