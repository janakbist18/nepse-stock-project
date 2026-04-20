"""
Generate comprehensive daily portfolio data for all 30 stocks (2012-2026)
Organized according to Rs. 2,00,000 investment allocation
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

class PortfolioDataGenerator:
    def __init__(self, initial_capital=200000, csv_dir=None):
        self.initial_capital = initial_capital
        self.csv_dir = csv_dir or r"c:\Users\ACER\Downloads\nepse_pipeline_project\nepse_pipeline_project"
        self.stocks_data = {}

        # 30 stocks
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

        logger.info(f"Successfully loaded {len(self.stocks_data)} stocks\n")

    def generate_allocation(self):
        """Calculate allocation for each stock"""
        logger.info("Calculating allocation for each stock...")

        capital_per_stock = self.initial_capital / len(self.stock_symbols)
        allocation = {}

        for symbol in self.stock_symbols:
            if symbol in self.stocks_data:
                df = self.stocks_data[symbol]
                first_price = df.iloc[0]['Close']
                shares = capital_per_stock / first_price

                allocation[symbol] = {
                    'capital': capital_per_stock,
                    'initial_price': first_price,
                    'shares': shares
                }

                logger.info(f"  {symbol}: Rs {capital_per_stock:>8,.0f} → {shares:>8.2f} shares @ Rs {first_price:>8.2f}")

        return allocation

    def generate_daily_portfolio(self, allocation):
        """Generate daily portfolio data with all stocks"""
        logger.info("\nGenerating daily portfolio data...")

        # Get all unique dates
        all_dates = set()
        for symbol in self.stocks_data:
            dates = self.stocks_data[symbol]['Date'].unique()
            all_dates.update(dates)

        all_dates = sorted(list(all_dates))
        logger.info(f"Processing {len(all_dates)} trading days\n")

        # Build daily data
        daily_data = []

        for date in all_dates:
            row = {'Date': date}
            total_portfolio_value = 0

            for symbol in sorted(self.stock_symbols):
                if symbol not in self.stocks_data:
                    continue

                df = self.stocks_data[symbol]
                day_record = df[df['Date'] == date]

                if len(day_record) > 0:
                    close_price = day_record.iloc[0]['Close']
                    volume = day_record.iloc[0]['Volume'] if 'Volume' in day_record.columns else 0
                    shares = allocation[symbol]['shares']
                    value = shares * close_price

                    # Store price and value for this stock on this date
                    row[f'{symbol}_Price'] = close_price
                    row[f'{symbol}_Value'] = value
                    row[f'{symbol}_Shares'] = shares

                    total_portfolio_value += value

            row['Total_Portfolio_Value'] = total_portfolio_value
            daily_data.append(row)

        daily_df = pd.DataFrame(daily_data)
        logger.info(f"Generated {len(daily_df)} daily records")

        return daily_df

    def generate_monthly_summary(self, daily_df):
        """Generate monthly summary statistics"""
        logger.info("Generating monthly summary...")

        daily_df['Date'] = pd.to_datetime(daily_df['Date'])
        daily_df['YearMonth'] = daily_df['Date'].dt.to_period('M')

        monthly_data = []

        for year_month, group in daily_df.groupby('YearMonth'):
            first_date = group.iloc[0]['Date']
            last_date = group.iloc[-1]['Date']
            first_value = group.iloc[0]['Total_Portfolio_Value']
            last_value = group.iloc[-1]['Total_Portfolio_Value']
            max_value = group['Total_Portfolio_Value'].max()
            min_value = group['Total_Portfolio_Value'].min()
            avg_value = group['Total_Portfolio_Value'].mean()

            monthly_return = ((last_value - first_value) / first_value * 100) if first_value > 0 else 0

            monthly_data.append({
                'YearMonth': str(year_month),
                'First_Date': first_date,
                'Last_Date': last_date,
                'Opening_Value': first_value,
                'Closing_Value': last_value,
                'High_Value': max_value,
                'Low_Value': min_value,
                'Avg_Value': avg_value,
                'Monthly_Return_Pct': monthly_return
            })

        monthly_df = pd.DataFrame(monthly_data)
        logger.info(f"Generated {len(monthly_df)} monthly summaries\n")

        return monthly_df

    def export_data(self, daily_df, monthly_df, allocation):
        """Export all data to CSV and Excel"""
        output_dir = Path(self.csv_dir)

        logger.info("="*100)
        logger.info("EXPORTING DATA")
        logger.info("="*100 + "\n")

        # Daily data
        daily_csv = output_dir / "All_30Stocks_14Years_Daily_Portfolio.csv"
        daily_df.to_csv(daily_csv, index=False)
        logger.info(f"✓ Daily portfolio data: {daily_csv.name}")
        logger.info(f"  Records: {len(daily_df)}")
        logger.info(f"  Columns: {len(daily_df.columns)}")

        # Monthly summary
        monthly_csv = output_dir / "All_30Stocks_14Years_Monthly_Summary.csv"
        monthly_df.to_csv(monthly_csv, index=False)
        logger.info(f"\n✓ Monthly summary: {monthly_csv.name}")
        logger.info(f"  Records: {len(monthly_df)}")

        # Allocation details
        allocation_df = pd.DataFrame([
            {
                'Symbol': symbol,
                'Capital_Allocated': allocation[symbol]['capital'],
                'Initial_Price': allocation[symbol]['initial_price'],
                'Shares_Bought': allocation[symbol]['shares']
            }
            for symbol in sorted(allocation.keys())
        ])

        allocation_csv = output_dir / "All_30Stocks_2Lakhs_Allocation.csv"
        allocation_df.to_csv(allocation_csv, index=False)
        logger.info(f"\n✓ Allocation details: {allocation_csv.name}")
        logger.info(f"  Total Capital: Rs {allocation_df['Capital_Allocated'].sum():,.0f}")

        # Excel workbook with multiple sheets
        excel_file = output_dir / "All_30Stocks_14Years_Complete_Data.xlsx"
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            daily_df.to_excel(writer, sheet_name='Daily Data', index=False)
            monthly_df.to_excel(writer, sheet_name='Monthly Summary', index=False)
            allocation_df.to_excel(writer, sheet_name='Allocation', index=False)

            logger.info(f"\n✓ Excel workbook: {excel_file.name}")

        logger.info("\n" + "="*100)
        logger.info(f"All files exported to: {output_dir}")
        logger.info("="*100)

        return daily_df, monthly_df, allocation_df

def main():
    """Main execution"""
    logger.info("\n" + "="*100)
    logger.info("30 STOCKS - 14 YEARS DAILY DATA GENERATOR")
    logger.info("Investment: Rs 2,00,000 | Period: 2012-2026")
    logger.info("="*100 + "\n")

    # Create generator
    generator = PortfolioDataGenerator(initial_capital=200000)

    # Load data
    generator.load_stock_data()

    # Generate allocation
    allocation = generator.generate_allocation()

    # Generate daily portfolio
    daily_df = generator.generate_daily_portfolio(allocation)

    # Generate monthly summary
    monthly_df = generator.generate_monthly_summary(daily_df)

    # Export data
    generator.export_data(daily_df, monthly_df, allocation)

    logger.info("\n✓ Data generation completed successfully!\n")

if __name__ == "__main__":
    main()
