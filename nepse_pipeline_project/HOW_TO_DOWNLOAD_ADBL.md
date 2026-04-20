# How to Download ADBL Real Data from ShareSansar.com

## Automatic Method (Using Playwright)

### Option 1: Run Provided Script

```bash
python download_adbl_sharesansar.py
```

This script will:

- Open https://www.sharesansar.com/company/ADBL in a browser
- Extract historical data from the table
- Save to `ADBL_sharesansar_real_data.csv`

---

## Manual Download (Step by Step)

### Step 1: Go to ADBL Company Page

- **URL:** https://www.sharesansar.com/company/ADBL
- Open in your web browser

### Step 2: Find Historical Data Table

- Scroll down on the page
- Look for a table labeled "Historical Data" or "Price History"
- The table typically shows:
  - **Date** (YYYY-MM-DD format)
  - **Open** (Opening Price)
  - **High** (Day's High)
  - **Low** (Day's Low)
  - **Close** (Closing Price)
  - **Volume** (Number of shares traded)
  - **Amount** (Trading Value in Rs)
  - **Change** (Price change from previous day)
  - **Change%** (Percentage change)

### Step 3: Export Data

Look for one of these export options:

#### Option A: Browser Export Button

- Find **"Export"** or **"Download"** button near the table (usually top-right)
- Click it and select:
  - **CSV** (for spreadsheet/analysis)
  - **Excel** (for .xlsx format)
  - **PDF** (for printing/archival)

#### Option B: Table Copy

1. Right-click on the table
2. Select "Copy Table" or similar option
3. Paste into Excel/Google Sheets
4. Save as CSV

#### Option C: Browser Table Extraction

1. Press **F12** to open Developer Tools
2. Go to **Console** tab
3. Run this JavaScript:

```javascript
// Extract table data as CSV
let rows = [];
document.querySelectorAll("table tbody tr").forEach((tr) => {
  let cols = [];
  tr.querySelectorAll("td").forEach((td) => {
    cols.push(td.textContent.trim());
  });
  rows.push(cols.join(","));
});
let csv = rows.join("\n");
// Copy to clipboard
navigator.clipboard.writeText(csv);
console.log("Table data copied to clipboard");
// Paste into a file or spreadsheet
```

---

## File Locations for Downloaded Data

### After downloading, save to:

```
c:\Users\ACER\Downloads\nepse_pipeline_project\nepse_pipeline_project\
├── ADBL_sharesansar_real_data.csv  ← Save downloaded file here
└── ADBL_sharesansar_raw.xlsx       ← Or Excel file
```

---

## Processing Downloaded Data

### Option 1: Automatically Process

Run this Python script after downloading:

```python
import pandas as pd

# Load the downloaded CSV
df = pd.read_csv('ADBL_sharesansar_real_data.csv')

# Clean data
df['Date'] = pd.to_datetime(df['Date'])
df = df.sort_values('Date').reset_index(drop=True)

# Add missing columns
df.insert(1, 'Symbol', 'ADBL')
df.insert(2, 'Company', 'Agricultural Development Bank Limited')

# Save cleaned version
df.to_csv('ADBL_20years_daily_cleaned.csv', index=False)

print(f"✓ Processed {len(df)} records")
print(f"Date Range: {df['Date'].min()} to {df['Date'].max()}")
print(f"Price Range: Rs {df['Close'].min():.2f} - Rs {df['Close'].max():.2f}")
```

### Option 2: Use Provided Script

```bash
python process_adbl_download.py ADBL_sharesansar_raw_data.csv
```

---

## Alternative Data Sources

### NEPSE Official Website

- **URL:** https://www.nepalstock.com.np/
- **Data Available:** Official NEPSE index data
- **Note:** May require registration for historical data

### MeroLagani

- **URL:** https://www.merolagani.com/
- **Data:** Stock prices with technical analysis
- **Export:** Sometimes available through their API

### Yahoo Finance (International)

```python
import yfinance as yf
df = yf.download('ADBL.NP', start='2010-01-01')
```

---

## Expected Data Format

After downloading, your CSV should look like:

| Date       | Symbol | Company                               | Open    | High    | Low     | Close   | Volume | Change | Change% |
| ---------- | ------ | ------------------------------------- | ------- | ------- | ------- | ------- | ------ | ------ | ------- |
| 2010-01-04 | ADBL   | Agricultural Development Bank Limited | 1000.00 | 1005.50 | 998.75  | 1003.25 | 5400   | 3.25   | 0.32%   |
| 2010-01-05 | ADBL   | Agricultural Development Bank Limited | 1002.00 | 1008.00 | 1000.00 | 1005.50 | 4800   | 2.25   | 0.22%   |

---

## Troubleshooting

### Issue: No Export Button Visible

**Solution:**

- Check if table is paginated (there might be multiple pages)
- Try right-clicking on table header
- Look for menu (⋮) icon in table

### Issue: Data Too Old (Pre-2010)

**Reason:** ADBL IPO was around 2010

- Real data might not exist before 2010
- Use available data from 2010 onwards

### Issue: Limited Rows Visible

**Solution:**

- Check pagination at bottom of table
- Click "Load All" or increase "Rows per page"
- Some sites limit pagination, may need to load page by page

### Issue: Formatting Problems

**Solution:**

- Ensure dates are in YYYY-MM-DD format
- Remove any currency symbols (Rs) from numbers
- Convert "Volume" to numeric (remove commas)

---

## Verification Steps

After downloading, verify data quality:

```python
import pandas as pd

df = pd.read_csv('ADBL_downloaded.csv')

# Check 1: Date range
print(f"Earliest: {df['Date'].min()}")
print(f"Latest: {df['Date'].max()}")

# Check 2: No missing values in key columns
print(df[['Date', 'Close', 'Volume']].isnull().sum())

# Check 3: Data integrity
print(f"Total Records: {len(df)}")
print(f"Duplicate Dates: {df['Date'].duplicated().sum()}")

# Check 4: Price sanity
print(f"Min Close: Rs {df['Close'].min():.2f}")
print(f"Max Close: Rs {df['Close'].max():.2f}")
print(f"Latest: Rs {df['Close'].iloc[-1]:.2f}")
```

---

## Questions?

If you have trouble downloading:

1. Check ShareSansar website is accessible
2. Try clearing browser cache
3. Use different browser (Chrome/Firefox/Edge)
4. Check if JavaScript is enabled
5. Try manual copy-paste from table to Excel first

---

**Created:** April 12, 2026
**Purpose:** Guide for downloading real ADBL data from ShareSansar.com
