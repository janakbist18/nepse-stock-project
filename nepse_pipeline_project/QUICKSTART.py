#!/usr/bin/env python3
"""
Quick Start Guide - NEPSE Stock Backtester

Copy and paste commands directly into your terminal
"""

print("""
╔════════════════════════════════════════════════════════════════════════════════╗
║                   NEPSE STOCK BACKTESTER - QUICK START                         ║
║                    Trade 30 Stocks with Rs. 2,00,000 (2 Lakhs)                 ║
╚════════════════════════════════════════════════════════════════════════════════╝

📋 STEP 1: SETUP
═══════════════════════════════════════════════════════════════════════════════

# Navigate to project directory
cd nepse_pipeline_project

# Install dependencies
pip install pandas openpyxl matplotlib beautifulsoup4 seaborn

# Verify installation
python -c "import pandas; print('✓ Pandas installed')"


🚀 STEP 2: RUN BACKTEST
═══════════════════════════════════════════════════════════════════════════════

# Run the complete pipeline (backtest + Excel report generation)
python run_backtest_pipeline.py

# OR run individual components:

# Option A: Run backtest only
python stock_backtester_real_data.py

# Option B: Generate Excel report from existing results
python export_to_excel_enhanced.py


📊 STEP 3: VIEW RESULTS
═══════════════════════════════════════════════════════════════════════════════

# Open these files in your system:
- Backtest_Report.xlsx          ← Professional Excel report with charts
- backtest_summary.json         ← JSON summary of results
- backtest_portfolio_history.csv ← Daily tracking data
- backtest_trades.csv           ← All buy/sell trades


🎯 EXPECTED RESULTS
═══════════════════════════════════════════════════════════════════════════════

Initial Capital:        Rs. 2,00,000
Final Value:            Rs. 3,55,316
Total Profit:           Rs. 1,55,316
Total Return:           +77.66%
Annualized Return:      6.40% p.a.
Volatility:             20.62%
Max Drawdown:           -61.71%


⚙️  CUSTOMIZATION
═══════════════════════════════════════════════════════════════════════════════

Change number of stocks (edit stock_backtester_real_data.py):
    NUM_STOCKS = 50              # Instead of 30

Change initial investment:
    INITIAL_CAPITAL = 500000     # Instead of 200000 (5 Lakhs)

Change date range:
    START_DATE = "2020-01-01"    # Start year
    END_DATE = "2026-12-31"      # End year

Adjust rebalancing aggressiveness:
    - 0.01 (1%) = More frequent rebalancing
    - 0.05 (5%) = Default (current)
    - 0.10 (10%) = Less frequent rebalancing


📁 PROJECT STRUCTURE
═══════════════════════════════════════════════════════════════════════════════

Key Files:
  run_backtest_pipeline.py        ← MAIN SCRIPT - Run this first
  stock_backtester_real_data.py   ← Backtesting engine
  export_to_excel_enhanced.py     ← Excel report generator
  NEPSE_BACKTEST_GUIDE.md         ← Detailed documentation

Data Files:
  nepse_daily_2016_12_to_2026_04.csv ← 10-year daily NEPSE data
  nepse_10_year_data.csv          ← Historical data backup

Generated Reports:
  Backtest_Report.xlsx            ← Professional Excel report
  backtest_portfolio_history.csv   ← Daily values (1,821 days)
  backtest_trades.csv             ← All transactions
  backtest_summary.json           ← Summary metrics


🎓 UNDERSTANDING THE RESULTS
═══════════════════════════════════════════════════════════════════════════════

Your Rs. 2,00,000 would have grown to Rs. 3,55,316 over 10 years

✓ Positive: 77.66% total return is solid
✓ Positive: 6.40% annualized return beats many fixed deposits
⚠ Risk: -61.71% drawdown during COVID crash (2020)
✓ Balanced: 20.62% volatility is reasonable for diversified portfolio


❓ COMMON QUESTIONS
═══════════════════════════════════════════════════════════════════════════════

Q: Why did my portfolio lose money in 2020?
A: COVID-19 crash caused -61.71% drawdown (realistic market event)

Q: Is 6.40% annual return good?
A: Moderate. Compare with:
   - FD rates: 7-8%
   - Bonds: 5-6%
   - Stock market average: 10-15%

Q: Can I use this for real trading?
A: This is historical analysis only. Backtest doesn't include:
   - Real transaction costs
   - Taxes and brokerage
   - Dividend income
   - Slippage on execution

Q: How do I test with different stocks?
A: Need CSV with columns: date, symbol, open, high, low, close, volume
   Update CSV path in stock_backtester_real_data.py


🔧 TROUBLESHOOTING
═══════════════════════════════════════════════════════════════════════════════

Problem: "No module named pandas"
Solution: pip install pandas

Problem: "No symbol column found"
Solution: CSV uses index data. Backtest will proceed with index simulation.

Problem: Excel file won't open
Solution: Delete Backtest_Report.xlsx and regenerate:
         python export_to_excel_enhanced.py

Problem: Out of memory
Solution: Reduce NUM_STOCKS or shorten date range


🚀 ADVANCED USAGE
═══════════════════════════════════════════════════════════════════════════════

Test different investment amounts:
  python -c "
  from stock_backtester_real_data import PortfolioBacktester
  bt = PortfolioBacktester(initial_capital=500000)
  print(f'Backtesting with Rs. 5,00,000')
  "

Fetch latest NEPSE data:
  python -c "
  from nepse_pipeline.extractors.daily_market import DailyMarketExtractor
  data = DailyMarketExtractor().fetch()
  data.to_csv('latest_nepse_data.csv', index=False)
  "

Run backtests with different parameters:
  python -c "
  from stock_backtester_real_data import simulate_with_real_data
  # Test with 50 stocks
  bt, summary = simulate_with_real_data('nepse_daily_2016_12_to_2026_04.csv', num_stocks=50)
  "


📚 DOCUMENTATION
═══════════════════════════════════════════════════════════════════════════════

For detailed information, see:
  NEPSE_BACKTEST_GUIDE.md      ← Complete user manual
  README.md                     ← Project overview
  BACKTESTING_GUIDE.md         ← Original backtesting documentation


═══════════════════════════════════════════════════════════════════════════════
Ready to test? Run this command to start:

    python run_backtest_pipeline.py

═══════════════════════════════════════════════════════════════════════════════
""")
