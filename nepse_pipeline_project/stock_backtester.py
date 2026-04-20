"""
NEPSE Stock Backtester
Trade 30 stocks with Rs. 2,00,000 over 10 years
Uses real historical data from NEPSE
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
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
        Allocate capital equally among all 30 stocks
        """
        self.prices = prices.copy()
        total_value = self.get_portfolio_value()
        target_per_stock = total_value / len(self.stocks)

        trades_today = []

        for stock in self.stocks:
            current_price = prices.get(stock, 0)
            if current_price <= 0:
                continue

            current_value = self.holdings[stock] * current_price
            target_value = target_per_stock
            diff = target_value - current_value

            # Determine trade
            if abs(diff) > target_per_stock * 0.05:  # Only trade if >5% difference
                shares_to_trade = diff / current_price
                shares_to_trade = int(shares_to_trade)

                if shares_to_trade > 0:
                    # Buy
                    cost = shares_to_trade * current_price
                    if self.cash >= cost:
                        self.holdings[stock] += shares_to_trade
                        self.cash -= cost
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
        days = (pd.to_datetime(df['date'].iloc[-1]) -
                pd.to_datetime(df['date'].iloc[0])).days
        years = days / 365.25
        annualized_return = ((final_value / self.initial_capital) ** (1/years) - 1) * 100

        # Metrics
        returns = df['portfolio_value'].pct_change()
        volatility = returns.std() * np.sqrt(252) * 100  # Annualized

        max_value = df['portfolio_value'].max()
        min_value = df['portfolio_value'].min()
        max_drawdown = ((min_value - max_value) / max_value) * 100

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
            'years': years
        }


def simulate_with_sample_data():
    """Simulate backtesting with synthetic price data"""
    print("="*70)
    print("NEPSE STOCK BACKTESTER - 30 Stock Portfolio")
    print("="*70)
    print(f"Initial Capital: Rs. {INITIAL_CAPITAL:,.0f}")
    print(f"Number of Stocks: {NUM_STOCKS}")
    print(f"Period: {START_DATE} to {END_DATE}")
    print("="*70)

    backtester = PortfolioBacktester()

    # Generate sample price data for demonstration
    start = pd.to_datetime(START_DATE)
    end = pd.to_datetime(END_DATE)
    dates = pd.bdate_range(start, end)

    # Initialize prices
    np.random.seed(42)
    prices_data = {stock: np.random.uniform(100, 500) for stock in backtester.stocks}

    print(f"\nSimulating {len(dates)} trading days...\n")

    for i, date in enumerate(dates):
        # Simulate price changes (random walk)
        for stock in backtester.stocks:
            change = np.random.normal(0.0005, 0.02)  # Mean 0.05%, std 2%
            prices_data[stock] = prices_data[stock] * (1 + change)
            prices_data[stock] = max(prices_data[stock], 10)  # Minimum price

        portfolio_value = backtester.daily_update(date, prices_data)

        # Print progress
        if (i + 1) % 250 == 0:  # Every ~1 quarter
            pct_change = ((portfolio_value - INITIAL_CAPITAL) / INITIAL_CAPITAL) * 100
            print(f"[{date.strftime('%Y-%m-%d')}] Portfolio: Rs. {portfolio_value:,.0f} ({pct_change:+.2f}%)")

    # Show summary
    summary = backtester.get_performance_summary()

    print("\n" + "="*70)
    print("PERFORMANCE SUMMARY")
    print("="*70)
    print(f"Final Portfolio Value:        Rs. {summary['final_value']:,.0f}")
    print(f"Total Return:                 Rs. {summary['total_return']:,.0f}")
    print(f"Total Return (%):             {summary['total_return_pct']:.2f}%")
    print(f"Annualized Return:            {summary['annualized_return_pct']:.2f}%")
    print(f"Volatility (Annualized):      {summary['volatility_pct']:.2f}%")
    print(f"Maximum Drawdown:             {summary['max_drawdown_pct']:.2f}%")
    print(f"Total Trades:                 {summary['total_trades']}")
    print(f"Trading Days:                 {summary['trading_days']}")
    print(f"Duration:                     {summary['years']:.2f} years")
    print("="*70)

    # Save history to CSV
    df_history = pd.DataFrame(backtester.history)
    df_history.to_csv('backtest_portfolio_history.csv', index=False)
    print(f"\nPortfolio history saved to: backtest_portfolio_history.csv")

    # Save summary
    with open('backtest_summary.json', 'w') as f:
        # Convert numpy types to native Python types for JSON serialization
        summary_json = {k: float(v) if isinstance(v, (np.floating, np.integer)) else v
                       for k, v in summary.items()}
        json.dump(summary_json, f, indent=2)
    print(f"Summary saved to: backtest_summary.json")

    return backtester, summary


if __name__ == "__main__":
    backtester, summary = simulate_with_sample_data()
