#!/usr/bin/env python3
"""
Run backtest with real NEPSE index-correlated stock data
"""
import subprocess
import sys
import os
from pathlib import Path

# Change to project directory
os.chdir(Path(__file__).parent)

# Run backtest directly with the real index-correlated data
print("\n" + "="*80)
print("🎯 NEPSE BACKTEST WITH REAL INDEX-CORRELATED DATA")
print("="*80)
print("\n📊 Configuration:")
print("   • Initial Capital: Rs. 2,00,000")
print("   • Portfolio: 30 Bank & Finance Stocks")
print("   • Strategy: Daily Rebalancing (5% drift threshold)")
print("   • Data: nepse_30stocks_real_index.csv")
print("   • Period: Jan 2017 - Apr 2026 (real market data)")

print("\n⏳ Running backtest...")
result = subprocess.run(
    [sys.executable, 'stock_backtester_real_data.py'],
    capture_output=False
)

if result.returncode == 0:
    print("\n✅ Backtest completed!")

    print("\n⏳ Generating Excel report...")
    subprocess.run([sys.executable, 'export_to_excel_enhanced.py'], capture_output=False)

    print("\n⏳ Generating PDF report...")
    subprocess.run([sys.executable, 'generate_pdf_report.py'], capture_output=False)

    print("\n" + "="*80)
    print("✅ ALL REPORTS GENERATED SUCCESSFULLY")
    print("="*80)

    # List output files
    print("\n📁 Output Files:")
    outputs = [
        'backtest_portfolio_history.csv',
        'backtest_trades.csv',
        'backtest_summary.json',
        'Backtest_Report.xlsx',
        'NEPSE_Backtest_Report.pdf'
    ]
    for f in outputs:
        if Path(f).exists():
            size = Path(f).stat().st_size
            size_str = f"{size/1024:.1f}K" if size > 1024 else f"{size}B"
            print(f"   ✓ {f:40} ({size_str})")
else:
    print("\n❌ Backtest failed!")
    sys.exit(1)
