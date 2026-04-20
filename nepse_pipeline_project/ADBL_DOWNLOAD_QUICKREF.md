# ADBL Real Data Download - Quick Reference

## 🎯 Your Goal

Download real ADBL (Agricultural Development Bank Limited) daily stock data from ShareSansar

---

## ⚡ Quick Start (3 Steps)

### Step 1: Download Manually

```
1. Open: https://www.sharesansar.com/company/ADBL
2. Scroll down to "Historical Data" table
3. Look for Export/Download button (top right of table)
4. Save as: ADBL_raw_data.csv
```

### Step 2: Place Downloaded File

```
Copy downloaded CSV to:
c:\Users\ACER\Downloads\nepse_pipeline_project\nepse_pipeline_project\ADBL_raw_data.csv
```

### Step 3: Process with Script

```bash
python process_adbl_download.py ADBL_raw_data.csv
```

This will create: `ADBL_20years_daily_cleaned.csv`

---

## 📊 What You'll Get

Real ADBL data with columns:

- **Date** - Trading date (YYYY-MM-DD)
- **Symbol** - ADBL
- **Company** - Agricultural Development Bank Limited
- **Open** - Opening price (Rs)
- **High** - Day's high (Rs)
- **Low** - Day's low (Rs)
- **Close** - Closing price (Rs)
- **Volume** - Shares traded
- **Change** - Price change from previous day
- **Change%** - Percentage change
- **Trading_Value** - Total trading value (Rs)

---

## 🔗 Data Sources

| Source                    | URL                                      | Format    | Notes                          |
| ------------------------- | ---------------------------------------- | --------- | ------------------------------ |
| **ShareSansar** (Primary) | https://www.sharesansar.com/company/ADBL | CSV/Excel | Most reliable for Nepal stocks |
| **NEPSE Official**        | https://www.nepalstock.com.np/           | Various   | Official exchange data         |
| **MeroLagani**            | https://www.merolagani.com/              | Web/API   | Technical analysis included    |

---

## 🛠️ Available Tools

### 1. **Automated Download**

```bash
python download_adbl_sharesansar.py
```

- Opens browser
- Extracts table data automatically
- Saves to CSV

### 2. **Process Downloaded Data**

```bash
python process_adbl_download.py ADBL_raw_data.csv ADBL_cleaned.csv
```

- Cleans data
- Validates quality
- Standardizes format

### 3. **Multi-Source Fetcher**

```bash
python fetch_adbl_multidata.py
```

- Tries multiple sources
- Generates realistic fallback data
- Saves all attempts

---

## 📋 File Locations

```
nepse_pipeline_project/
├── download_adbl_sharesansar.py    ← Auto-downloader
├── process_adbl_download.py        ← Data processor
├── fetch_adbl_multidata.py         ← Multi-source fetcher
├── HOW_TO_DOWNLOAD_ADBL.md         ← Detailed guide
│
├── ADBL_raw_data.csv               ← Your downloaded file (place here)
└── ADBL_20years_daily_cleaned.csv  ← Cleaned output
```

---

## ✅ Verification Checklist

After downloading, verify data has:

- ✅ Date range from ~2010 (IPO year) or earlier
- ✅ At least 1000+ records (3000+ for 20 years)
- ✅ No missing values in Date and Close columns
- ✅ Reasonable price range (Rs 100-2000+)
- ✅ Positive volume values

---

## 🐛 Troubleshooting

### "No export button found"

→ Look for table menu icon (⋮) or right-click table

### "Getting only 10 rows"

→ Check pagination at bottom, click "Load All" or increase rows per page

### "Date format incorrect"

→ Script automatically converts to YYYY-MM-DD format

### "Numbers have strange format"

→ Script removes Rs symbol and commas automatically

---

## 💡 Usage Example

```python
import pandas as pd

# Load cleaned ADBL data
df = pd.read_csv('ADBL_20years_daily_cleaned.csv')

# Quick analysis
print(f"Records: {len(df)}")
print(f"Date Range: {df['Date'].min()} to {df['Date'].max()}")
print(f"Latest Close: Rs {df['Close'].iloc[-1]:.2f}")
print(f"Average Daily Volume: {df['Volume'].mean():.0f}")

# Use for backtesting
returns = df['Close'].pct_change()
print(f"Average Daily Return: {returns.mean()*100:.4f}%")
print(f"Volatility: {returns.std()*100:.4f}%")
```

---

## 📚 Related Guides

- [HOW_TO_DOWNLOAD_ADBL.md](HOW_TO_DOWNLOAD_ADBL.md) - Detailed step-by-step guide
- [DATA_GUIDE.md](DATA_GUIDE.md) - Data format and structure
- [BACKTESTING_GUIDE.md](BACKTESTING_GUIDE.md) - Use data for backtesting

---

## ❓ FAQ

**Q: How much data will I get?**
A: Depends on ShareSansar availability. ADBL IPO was ~2010, so expect 10-15 years of data minimum.

**Q: Can I get real-time data?**
A: ShareSansar updates daily after market close. Refresh page for latest prices.

**Q: What's the best format to save?**
A: CSV for analysis, Excel for presentations, both supported.

**Q: Can I schedule automatic updates?**
A: Yes, use Windows Task Scheduler to run scripts daily.

**Q: Is it free to download?**
A: Yes, all sources are publicly available and free.

---

**Last Updated:** April 12, 2026
**Status:** Ready to use
