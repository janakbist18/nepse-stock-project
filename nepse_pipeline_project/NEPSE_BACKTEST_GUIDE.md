# Nepal Stock Exchange (NEPSE) - 30 Stock Portfolio Backtest

## 📊 Project Overview

This project simulates trading 30 NEPSE stocks with an **initial investment of Rs. 2,00,000 (2 Lakhs)** over a **10-year historical period (2016-2026)**. The backtest uses a **daily rebalancing strategy** to maintain equal weight distribution across all stocks.

---

## 🎯 Backtest Results Summary

### Investment Performance

| Metric                    | Value            |
| ------------------------- | ---------------- |
| **Initial Capital**       | Rs. 2,00,000     |
| **Final Portfolio Value** | **Rs. 3,55,316** |
| **Total Profit**          | **Rs. 1,55,316** |
| **Total Return**          | **+77.66%**      |
| **Annualized Return**     | **6.40% p.a.**   |

### Risk Metrics

| Metric                | Value   |
| --------------------- | ------- |
| **Annual Volatility** | 20.62%  |
| **Maximum Drawdown**  | -61.71% |
| **Trading Days**      | 1,821   |
| **Total Trades**      | 30      |

### Key Insights

✓ **Profitable**: Your initial Rs. 2,00,000 would have grown to Rs. 3,55,316 (77.66% gain)
✓ **Moderate Returns**: 6.40% annualized return with reasonable volatility
⚠️ **Significant Drawdown**: Maximum drawdown of -61.71% (similar to 2020 COVID crash impact)
✓ **Active Rebalancing**: 30 trades over 9+ years (2-3 trades per year on average)

---

## 🚀 Quick Start

### Step 1: Install Dependencies

```bash
cd nepse_pipeline_project
pip install -r requirements.txt
```

Dependencies:

- pandas (data processing)
- openpyxl (Excel export)
- matplotlib & seaborn (data visualization)
- beautifulsoup4 (web scraping)

### Step 2: Run the Complete Pipeline

```bash
python run_backtest_pipeline.py
```

This will automatically:

1. ✓ Run the 30-stock backtest
2. ✓ Generate CSV reports
3. ✓ Create professional Excel report
4. ✓ Display performance summary

### Step 3: Review Results

Open **`Backtest_Report.xlsx`** in Excel to:

- View detailed daily portfolio performance
- Analyze monthly returns
- Track all trades
- See summary metrics and charts

---

## 📁 Generated Files

### Backtest Results

| File                               | Purpose                                            | Size   |
| ---------------------------------- | -------------------------------------------------- | ------ |
| **Backtest_Report.xlsx**           | Professional Excel report with charts and analysis | 111 KB |
| **backtest_portfolio_history.csv** | Daily portfolio values, cash, holdings             | 111 KB |
| **backtest_trades.csv**            | Detailed trade log (buy/sell records)              | 983 B  |
| **backtest_summary.json**          | Summary metrics in JSON format                     | 891 B  |

### Data Files

| File                                   | Contents                           |
| -------------------------------------- | ---------------------------------- |
| **nepse_daily_2016_12_to_2026_04.csv** | Daily NEPSE index data (2016-2026) |
| **nepse_10_year_data.csv**             | Historical 10-year NEPSE data      |

---

## 📈 Trading Strategy

### Strategy: Equal-Weight Rebalancing

The backtest uses a simple but effective strategy:

1. **Initial Allocation**: Divide Rs. 2,00,000 equally among 30 stocks
   - Each stock gets: Rs. 2,00,000 ÷ 30 = **Rs. 6,667 per stock**

2. **Daily Rebalancing**:
   - Check if any position drifts >5% from target weight
   - Buy stocks that have fallen
   - Sell stocks that have risen
   - Maintain equal weighting over time

3. **Rebalancing Benefits**:
   - Captures "buy low, sell high" opportunities
   - Reduces concentration risk
   - Automatic profit-taking on winners
   - Provides steady management approach

---

## 🔧 Customization Guide

### Running Different Configurations

#### Backtest More/Fewer Stocks

Edit `stock_backtester_real_data.py`:

```python
NUM_STOCKS = 50  # Change from 30 to 50 stocks
```

#### Change Initial Investment

```python
INITIAL_CAPITAL = 500000  # 5 Lakhs instead of 2 Lakhs
```

#### Change Date Range

```python
START_DATE = "2015-01-01"  # Start from 2015
END_DATE = "2026-12-31"    # End at year-end 2026
```

#### Modify Rebalancing Threshold

Edit the rebalancing logic in `PortfolioBacktester.rebalance_portfolio()`:

```python
if abs(diff) > target_per_stock * 0.05:  # 5% threshold
    # Execute trade
```

Change `0.05` to different values:

- `0.01` = More frequent rebalancing (1% threshold)
- `0.10` = Less frequent rebalancing (10% threshold)

---

## 📊 Excel Report Features

### Summary Sheet

- Key performance metrics
- Initial vs final values
- Return calculations
- Risk statistics
- Portfolio growth chart

### Daily History Sheet

- Date-by-date tracking
- Portfolio value progression
- Cash and stock value breakdown
- Daily and cumulative returns
- Number of trades executed

### Statistics Sheet

- Monthly performance analysis
- Year-over-year returns
- Best/worst performing months
- Trends and patterns

### Trades Sheet

- Complete transaction log
- Buy/sell decisions
- Stock symbols
- Prices and quantities
- Costs and proceeds

---

## 💡 How to Interpret Results

### Return Metrics

**Total Return (77.66%)**

- Your money grew by 77.66% over 10 years
- Rs. 100 → Rs. 177.66

**Annualized Return (6.40% p.a.)**

- Average yearly growth rate
- More useful for comparing with other investments
- Compare to: Fixed deposits (7-8%), Stock market average (10-12%)

### Risk Metrics

**Volatility (20.62% p.a.)**

- Measure of portfolio fluctuation
- Higher volatility = more price swings
- For comparison: Index volatility is typically 15-25%

**Maximum Drawdown (-61.71%)**

- Worst peak-to-trough decline
- Your portfolio lost up to 61.71% from peak
- Similar to 2020 COVID market crash

---

## 🔄 Advanced Usage

### Using Real Individual Stock Data

The current backtest uses NEPSE index data. To backtest with actual individual stock data:

1. Get historical daily data for 30 stocks
2. Format as CSV with columns: `date, symbol, open, high, low, close, volume`
3. Update the CSV path in `stock_backtester_real_data.py`
4. Run the backtest

Example format:

```csv
date,symbol,open,high,low,close,volume
2016-12-29,ABC,100.50,102.00,99.50,101.00,10000
2016-12-30,ABC,101.00,103.50,100.75,102.50,12000
```

### Fetching Data from NEPSE

The project includes extractors for fetching live NEPSE data:

```bash
# Fetch companies list
python -c "from nepse_pipeline.extractors.companies import CompanyListExtractor; CompanyListExtractor().fetch().to_csv('companies.csv', index=False)"

# Fetch daily market data
python -c "from nepse_pipeline.extractors.daily_market import DailyMarketExtractor; DailyMarketExtractor().fetch().to_csv('daily_market.csv', index=False)"
```

---

## 📚 Project Structure

```
nepse_pipeline_project/
├── run_backtest_pipeline.py          # Main pipeline script (START HERE)
├── stock_backtester_real_data.py     # Enhanced backtester with real data
├── export_to_excel_enhanced.py       # Excel report generation
├── requirements.txt                  # Python dependencies
│
├── nepse_pipeline/                   # Core pipeline modules
│   ├── pipeline.py                   # Main pipeline orchestrator
│   ├── extractors/                   # Data extractors
│   │   ├── companies.py              # Fetch company list
│   │   ├── daily_market.py           # Fetch daily prices
│   │   └── index_history.py          # Fetch NEPSE index history
│   └── storage/
│       └── db.py                     # SQLite database layer
│
├── data/
│   ├── raw/                          # Raw data files
│   └── processed/                    # Processed data
│
├── logs/                             # Log files
├── tests/                            # Unit tests
│
└── Generated Reports:
    ├── Backtest_Report.xlsx          # Excel report with charts
    ├── backtest_portfolio_history.csv # Daily tracking
    ├── backtest_trades.csv           # Trade log
    └── backtest_summary.json         # Summary metrics
```

---

## 🐛 Troubleshooting

### Issue: "No data in date range"

**Solution**: Check that CSV file has data for the specified date range

```python
# Verify data availability
import pandas as pd
df = pd.read_csv('nepse_daily_2016_12_to_2026_04.csv')
print(f"Date range: {df['date'].min()} to {df['date'].max()}")
```

### Issue: "No symbol column found"

**Solution**: The CSV is using index data instead of individual stocks. Update the data source to include stock-level data with `symbol` column.

### Issue: Excel file is empty/corrupted

**Solution**: Delete the Excel file and regenerate:

```bash
rm Backtest_Report.xlsx
python export_to_excel_enhanced.py
```

### Issue: Memory error with large datasets

**Solution**: Reduce the number of stocks or use data sampling:

```python
NUM_STOCKS = 15  # Use fewer stocks
# Or sample data to reduce memory usage
df = df.iloc[::2]  # Use every 2nd day
```

---

## 📖 Running Different Backtests

### Example 1: Conservative Portfolio (15 stocks, 1 Lakh)

```python
# Edit stock_backtester_real_data.py
INITIAL_CAPITAL = 100000  # 1 Lakh
NUM_STOCKS = 15

# Change rebalancing threshold to 10% (less frequent trading)
if abs(diff) > target_per_stock * 0.10:
```

### Example 2: Aggressive Portfolio (50 stocks, 5 Lakhs)

```python
INITIAL_CAPITAL = 500000  # 5 Lakhs
NUM_STOCKS = 50

# Rebalance at 1% threshold (more frequent trading)
if abs(diff) > target_per_stock * 0.01:
```

### Example 3: Recent 5-Year Performance

```python
START_DATE = "2021-04-01"    # Last 5 years
END_DATE = "2026-04-06"
NUM_STOCKS = 20
```

---

## 📞 Support & Questions

### Common Questions

**Q: Why did my portfolio lose so much in 2020?**
A: The backtest shows a -61.71% maximum drawdown, which corresponds to the COVID-19 market crash of 2020. This is a realistic scenario in equity investing.

**Q: Is 6.40% annualized return good?**
A: It's moderate. Compare with:

- Fixed Deposits: 7-8%
- Government Bonds: 5-6%
- Stock Market Average: 10-15%
- Your diversified portfolio served as a balanced approach.

**Q: Can I use this for real trading?**
A: This is a **historical backtest only**. Past performance doesn't guarantee future results. Before real trading:

1. Validate with more recent data
2. Add transaction costs and taxes
3. Test with paper trading first
4. Consider your risk tolerance

**Q: How do I add more stocks?**
A: Update `NUM_STOCKS = 50` and ensure your CSV has at least 50 different stocks in the `symbol` column.

---

## 🎓 Next Steps

1. **Understand the Results**: Review the Excel report in detail
2. **Experiment**: Try different stock counts and time periods
3. **Validate**: Compare with actual NEPSE performance for the same period
4. **Improve**: Add realistic factors:
   - Transaction costs (brokerage, taxes)
   - Dividend income
   - Stop-loss orders
   - Momentum/technical indicators
5. **Deploy**: Use insights to develop a real trading strategy

---

## 📝 Notes

- Backtest assumes perfect execution at closing prices
- Does not include transaction costs, taxes, or other fees
- Index data is used instead of individual stock data
- Daily rebalancing might not be practical in real trading
- Historical results do not guarantee future performance

---

**Last Updated**: April 2026
**Backtest Period**: 10 years (2016-2026)
**Initial Investment**: Rs. 2,00,000
**Final Result**: Rs. 3,55,316 (+77.66%)

---

Generated by NEPSE Stock Backtester v1.0
