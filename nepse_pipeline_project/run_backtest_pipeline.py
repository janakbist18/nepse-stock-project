#!/usr/bin/env python3
"""
NEPSE Stock Backtesting Pipeline
Complete workflow: Data -> Backtest -> Excel Report

This script:
1. Runs 30-stock portfolio backtest with Rs. 2,00,000 initial capital
2. Generates detailed CSV reports
3. Creates professional Excel report with charts
4. Displays performance summary
"""

import os
import sys
import logging
from pathlib import Path
import subprocess

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BacktestingPipeline:
    def __init__(self, root_dir=None):
        self.root_dir = Path(root_dir) if root_dir else Path.cwd()
        logger.info(f"Pipeline root directory: {self.root_dir}")

    def run_backtest(self):
        """Execute the backtest"""
        print("\n" + "="*80)
        print("STEP 1: Running NEPSE Stock Backtest")
        print("="*80)

        try:
            # Try the enhanced backtester first
            script = self.root_dir / 'stock_backtester_real_data.py'

            if not script.exists():
                logger.warning(f"Enhanced backtester not found: {script}")
                script = self.root_dir / 'stock_backtester.py'

            if not script.exists():
                logger.error(f"Backtester script not found")
                return False

            logger.info(f"Running backtest script: {script}")

            # Run the backtester
            result = subprocess.run(
                [sys.executable, str(script)],
                cwd=str(self.root_dir),
                capture_output=False,
                text=True
            )

            if result.returncode != 0:
                logger.error("Backtest failed")
                return False

            logger.info("✓ Backtest completed successfully")
            return True

        except Exception as e:
            logger.error(f"Error running backtest: {e}")
            return False

    def generate_excel_report(self):
        """Generate Excel report from backtest results"""
        print("\n" + "="*80)
        print("STEP 2: Generating Excel Report")
        print("="*80)

        try:
            script = self.root_dir / 'export_to_excel_enhanced.py'

            if not script.exists():
                logger.warning(f"Enhanced export not found: {script}")
                script = self.root_dir / 'export_to_excel.py'

            if not script.exists():
                logger.error(f"Excel export script not found")
                return False

            logger.info(f"Running export script: {script}")

            result = subprocess.run(
                [sys.executable, str(script)],
                cwd=str(self.root_dir),
                capture_output=False,
                text=True
            )

            if result.returncode != 0:
                logger.error("Export failed")
                return False

            logger.info("✓ Excel report generated successfully")
            return True

        except Exception as e:
            logger.error(f"Error generating Excel report: {e}")
            return False

    def display_summary(self):
        """Display backtest summary"""
        print("\n" + "="*80)
        print("STEP 3: Summary Results")
        print("="*80)

        try:
            import json

            summary_file = self.root_dir / 'backtest_summary.json'

            if not summary_file.exists():
                logger.warning("Summary file not found")
                return False

            with open(summary_file, 'r') as f:
                summary = json.load(f)

            print("\n📊 BACKTEST RESULTS SUMMARY:")
            print("-" * 80)
            print(f"  Initial Capital:              Rs. {summary.get('initial_capital', 0):>12,.2f}")
            print(f"  Final Portfolio Value:        Rs. {summary.get('final_value', 0):>12,.2f}")
            print(f"  Total Profit/Loss:            Rs. {summary.get('total_return', 0):>12,.2f}")
            print(f"  Total Return:                 {summary.get('total_return_pct', 0):>14.2f}%")
            print(f"  Annualized Return:            {summary.get('annualized_return_pct', 0):>14.2f}% p.a.")
            print(f"  Volatility (Annual):          {summary.get('volatility_pct', 0):>14.2f}%")
            print(f"  Maximum Drawdown:             {summary.get('max_drawdown_pct', 0):>14.2f}%")
            print(f"  Total Trades Executed:        {int(summary.get('total_trades', 0)):>14,}")
            print(f"  Trading Days Simulated:       {int(summary.get('trading_days', 0)):>14,}")
            print(f"  Duration (Years):             {summary.get('years', 0):>14.2f}")
            print(f"  Number of Stocks:             {len(summary.get('stocks_traded', [])):>14}")
            print("-" * 80)

            # Success indicator
            final_value = summary.get('final_value', 0)
            initial = summary.get('initial_capital', 200000)
            if final_value > initial:
                gain_pct = ((final_value - initial) / initial) * 100
                print(f"\n✓ PROFIT! Your Rs. {initial:,.0f} grew to Rs. {final_value:,.2f} ({gain_pct:+.2f}%)")
            else:
                loss_pct = ((final_value - initial) / initial) * 100
                print(f"\n✗ LOSS: Your Rs. {initial:,.0f} became Rs. {final_value:,.2f} ({loss_pct:.2f}%)")

            print("\n📁 Generated Files:")
            print("-" * 80)

            files_to_check = [
                ('backtest_portfolio_history.csv', 'Daily portfolio tracking'),
                ('backtest_trades.csv', 'Detailed trade log'),
                ('backtest_summary.json', 'Results summary (JSON)'),
                ('Backtest_Report.xlsx', 'Professional Excel report'),
            ]

            for filename, description in files_to_check:
                filepath = self.root_dir / filename
                if filepath.exists():
                    size = filepath.stat().st_size
                    size_str = f"{size / 1024:.1f} KB" if size > 1024 else f"{size} bytes"
                    print(f"  ✓ {filename:<35} {description:<30} ({size_str})")
                else:
                    print(f"  - {filename:<35} {description:<30} (not found)")

            print("-" * 80)
            return True

        except Exception as e:
            logger.error(f"Error displaying summary: {e}")
            return False

    def run_full_pipeline(self):
        """Run complete backtesting pipeline"""
        print("\n" + "═"*80)
        print("  NEPSE STOCK BACKTESTING PIPELINE - 30 Stock Portfolio")
        print("═"*80)
        print(f"  Initial Capital: Rs. 2,00,000")
        print(f"  Period: 10 Years (2016-2026)")
        print(f"  Strategy: Equal-Weight Rebalancing")
        print("═"*80)

        # Step 1: Run backtest
        if not self.run_backtest():
            logger.error("Pipeline failed at backtest step")
            return False

        # Step 2: Generate Excel report
        if not self.generate_excel_report():
            logger.warning("Pipeline completed backtest but failed at Excel report generation")
            # Continue anyway to show summary

        # Step 3: Display summary
        self.display_summary()

        print("\n" + "═"*80)
        print("  ✓ PIPELINE COMPLETED SUCCESSFULLY")
        print("═"*80 + "\n")

        return True


def main():
    """Main entry point"""
    try:
        # Determine root directory
        root_dir = Path(__file__).parent

        # Create and run pipeline
        pipeline = BacktestingPipeline(root_dir)
        success = pipeline.run_full_pipeline()

        return 0 if success else 1

    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
