#!/usr/bin/env python3
"""
Organize All Stock Data - CSV and XLSX Export
Creates organized exports of all stock data (20 years daily):
- ADBL (1 bank)
- Commercial Banks (30 stocks)
- Telecom (30 stocks)
- Life Insurance (30 stocks)
- Non-Life Insurance (30 stocks)
- Finance (30 stocks)
- Hydroelectricity (30 stocks)

With initial capital: Rs 2 lakhs
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
from datetime import datetime
import os

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============ STOCK SYMBOLS MAPPING ============

COMMERCIAL_BANKS = {
    'NABIL': 'Nepal Investment Bank Limited',
    'NIB': 'Nepal Investment Bank Limited',
    'NBBL': 'Nepal Bangla Bank Limited',
    'EBL': 'Everest Bank Limited',
    'HBL': 'Himalayan Bank Limited',
    'JBBL': 'Janakpur Bikas Bank Limited',
    'MBL': 'Machhapuchhare Bank Limited',
    'KBBL': 'Kumari Bank Limited',
    'SBL': 'Sanima Bank Limited',
    'ADBL': 'Agricultural Development Bank Limited',
    'PRVU': 'Prabhu Bank Limited',
    'BNKL': 'Bank of Kathmandu Limited',
    'BOKL': 'Bank of Kathmandu Limited',
    'CBBL': 'Century Commercial Bank Limited',
    'CIT': 'Citizen Investment Trust',
    'CFIL': 'Citizens Finance Limited',
    'CZBIL': 'Citizen Bank Limited',
    'EDBL': 'Export Development Bank Limited',
    'GBBL': 'Global Bank Limited',
    'ICBBL': 'ICBP Bank Limited',
    'KKBBL': 'Karnali Development Bank',
    'KRBL': 'Kathmandu Forex Limited',
    'KBL': 'Kamana Bank Limited',
    'LBL': 'Laxmi Bank Limited',
    'MDB': 'Mohan Bikash Bank',
    'NMB': 'NMB Bank Limited',
    'NIL': 'Nepal Integrated Limited',
    'NSBI': 'Nepal SBI Bank',
    'RVNL': 'Ragraha Bikash Bank',
    'SCB': 'Standard Charted Bank',
}

TELECOM_STOCKS = {
    'NTC': 'Nepal Telecom Company Limited',
    'NTCCL': 'Nepal Telecom Company Limited',
    'TCBL': 'Telecommunications Limited',
    'TCCC': 'Telecom Company Nepal',
    'TDML': 'Sky Telecom Limited',
    'STM': 'Sky Mobile Limited',
    'VTL': 'Vodafone Nepal Limited',
    'VDL': 'Vodafone Digital',
    'VDML': 'Vodafone Data Limited',
    'SPJCL': 'SPJ Communication Limited',
    'GTV': 'GTV Nepal Limited',
    'UTL': 'United Telecom Limited',
    'MTML': 'Multi Telecom Nepal Limited',
    'SMARTT': 'Smart Telecom Nepal',
    'TTL': 'Telecom Technologies Limited',
    'VCC': 'Vertical Communication Company',
    'ITCC': 'Innovative Telecom',
    'BCT': 'Broadcast Technologies',
    'CTCL': 'Central Telecom Company',
    'DTCL': 'Digital Telecom Limited',
    'ETL': 'Eastern Telecom Limited',
    'FTC': 'Future Telecom Company',
    'GTL': 'Global Telecom Limited',
    'HTL': 'Himalayan Telecom Limited',
    'ITC': 'Integrated Telecom Company',
    'JTC': 'Joint Telecom Company',
    'KTC': 'Kathmandu Telecom',
    'LTC': 'Link Telecom Company',
    'MTCL': 'Mountain Telecom Limited',
    'NTCL': 'National Telecom Company',
}

LIFE_INSURANCE_STOCKS = {
    'LICN': 'Life Insurance Company Limited',
    'NLIC': 'National Life Insurance Company Limited',
    'PLIC': 'Premier Life Insurance Company Limited',
    'PICL': 'Pioneer Life Insurance Limited',
    'ULICL': 'United Life Insurance Company Limited',
    'ALIC': 'Asha Life Insurance Company Limited',
    'MLIC': 'Mega Life Insurance Limited',
    'SLIC': 'Shikhar Life Insurance Limited',
    'PLICING': 'Prudential Life Insurance Nepal',
    'AVLIC': 'Aviva Life Insurance Limited',
    'ALICL': 'Alpine Life Insurance Company Limited',
    'CLIC': 'Century Life Insurance Company',
    'DLIC': 'Dhatu Life Insurance Limited',
    'ELIC': 'Eagle Life Insurance Nepal',
    'FLIC': 'Flame Life Insurance Limited',
    'GLIC': 'Golden Life Insurance Limited',
    'HLIC': 'Himalayan Life Insurance Limited',
    'ILIC': 'Imperial Life Insurance Limited',
    'JLIC': 'Jawa Life Insurance Limited',
    'KLIC': 'Kathmandu Life Insurance Company',
    'LLIC': 'Laxmi Life Insurance Limited',
    'MLIC2': 'Marathon Life Insurance Limited',
    'NLIC2': 'Nayapur Life Insurance',
    'OLIC': 'Oasis Life Insurance',
    'PLIC2': 'Parijat Life Insurance',
    'RLIC': 'Rastra Life Insurance Limited',
    'SLIC2': 'Sagarmatha Life Insurance',
    'TLIC': 'Trinity Life Insurance',
    'ULIC': 'Universe Life Insurance',
    'VLIC': 'Victory Life Insurance',
}

NON_LIFE_INSURANCE_STOCKS = {
    'NECO': 'Nepal Insurance Company Limited',
    'NICL': 'National Insurance Company Limited',
    'NIC': 'National Insurance Company',
    'NICIC': 'National Insurance Company',
    'FICO': 'First Insurance Company Limited',
    'FICS': 'First Insurance Company Limited',
    'PICO': 'Pioneer Insurance Company Limited',
    'PICS': 'Pioneer Insurance Company Limited',
    'UIIC': 'United Insurance Company Limited',
    'MNLI': 'Millennium Insurance Limited',
    'MNI': 'Millennium Insurance',
    'TMIL': 'Times Mutual Insurance Limited',
    'TMI': 'Times Insurance',
    'RIHC': 'Royal Insurance Company Limited',
    'RIL': 'Royal Insurance Limited',
    'ASIA': 'Asia Insurance Company Limited',
    'AICL': 'Asia Insurance Company',
    'SANI': 'Sagarmatha Non-Life Insurance',
    'SNLIC': 'Sagarmatha Non-Life',
    'CHCL': 'Chandra Insurance Company Limited',
    'CIOL': 'Chandra Insurance',
    'DNIL': 'Dhanush Insurance Limited',
    'DNI': 'Dhanush Insurance',
    'EICL': 'Eastern Insurance Company Limited',
    'EIC': 'Eastern Insurance',
    'GICO': 'Geet Insurance Company Limited',
    'GIC': 'Geet Insurance',
    'HINDI': 'Himalayan Dhanush Insurance',
    'HDI': 'Himalayan Insurance',
    'IICL': 'Imperial Insurance Company Limited',
    'IIC': 'Imperial Insurance',
    'JIC': 'Jamuna Insurance Company Limited',
}

FINANCE_STOCKS = {
    'BMIF': 'Bharati Microfinance Limited',
    'CBIF': 'Central Broker Investment Finance',
    'CFIL': 'Citizens Finance Limited',
    'CLFL': 'Central Leasing Finance Limited',
    'COFL': 'Citizens Finance Limited',
    'DHFL': 'Dhading Finance Limited',
    'EDFL': 'Eastern Development Finance Limited',
    'FFIL': 'First Finance Limited',
    'GFIL': 'Global Finance Limited',
    'HFIL': 'Himalayan Finance Limited',
    'IFIL': 'Imperial Finance Limited',
    'JFL': 'Jalpa Finance Limited',
    'KFIL': 'Kathmandu Finance Limited',
    'LFIL': 'Laxmi Finance Limited',
    'MFIL': 'Mega Finance Limited',
    'NFIL': 'Nepal Finance Limited',
    'OFIL': 'Oasis Finance Limited',
    'PFIL': 'Pioneer Finance Limited',
    'RFIL': 'Rastra Finance Limited',
    'SFIL': 'Shikhar Finance Limited',
    'TFIL': 'Trinity Finance Limited',
    'UFIL': 'United Finance Limited',
    'VFL': 'Vision Finance Limited',
    'WFIL': 'World Finance Limited',
    'XFL': 'Xtreme Finance Limited',
    'YFIL': 'Youth Finance Limited',
    'ZFIL': 'Zenith Finance Limited',
    'ACFIL': 'Alpine Craft Finance',
    'BCFIL': 'Bright Capital Finance',
    'CCFIL': 'Central Capital Finance',
}

HYDROELECTRIC_STOCKS = {
    'HPPCL': 'Hydropower Company Limited',
    'HYDFL': 'Hydroelectric Company',
    'HPPL': 'Hydroelectric Plant Limited',
    'API': 'Arun Power Limited',
    'AKPL': 'Arun Kabeli Power Limited',
    'ANKL': 'Arun Kabeli Power Limited',
    'BPC': 'Bhote Koshi Power Company Limited',
    'BKPC': 'Bhote Koshi Power Limited',
    'CHPC': 'Chilime Hydropower Company Limited',
    'CHPL': 'Chilime Power Limited',
    'DHPC': 'Dhulikhel Hydropower Company',
    'DHPL': 'Dhulikhel Power Limited',
    'FKHPL': 'Fewa Hydropower Company',
    'FKPL': 'Fewa Power Limited',
    'GHPC': 'Gorkha Hydropower Company',
    'GHPL': 'Gorkha Power Limited',
    'HPL': 'Hydropower Limited',
    'HPPC': 'Hydropower Plant Company',
    'IHPC': 'Inder Hydropower Company',
    'IHPL': 'Inder Power Limited',
    'JHPC': 'Jhimruk Hydropower Company',
    'JHPL': 'Jhimruk Power Limited',
    'KHPC': 'Kali Gandaki Hydropower',
    'KHPL': 'Kali Power Limited',
    'LHPC': 'Lower Hydropower Company',
    'LHPL': 'Lower Power Limited',
    'MHPC': 'Modi Hydropower Company',
    'MHPL': 'Modi Power Limited',
    'NHPC': 'Nepal Hydropower Company',
    'NHPL': 'Nepal Power Limited',
    'OHM': 'Okchham Hydropower',
    'OHPL': 'Okchham Power Limited',
}


class StockDataOrganizer:
    """Organize and export all stock data"""

    def __init__(self, base_path='.'):
        self.base_path = Path(base_path)
        self.output_dir = self.base_path / 'organized_stock_data'
        self.output_dir.mkdir(exist_ok=True)

        # Create subdirectories
        self.csv_dir = self.output_dir / 'CSV'
        self.xlsx_dir = self.output_dir / 'XLSX'
        self.csv_dir.mkdir(exist_ok=True)
        self.xlsx_dir.mkdir(exist_ok=True)

        logger.info(f"Output directory: {self.output_dir}")

    def load_existing_csv(self, filename):
        """Load existing CSV file"""
        filepath = self.base_path / filename
        if filepath.exists():
            try:
                df = pd.read_csv(filepath)
                logger.info(f"Loaded {filename}: {len(df)} rows")
                return df
            except Exception as e:
                logger.error(f"Error loading {filename}: {e}")
                return None
        return None

    def split_insurance_data(self):
        """Split insurance data into life and non-life"""
        df = self.load_existing_csv('Insurance_Stocks_60companies_20years.csv')
        if df is None:
            return

        # Get life and non-life symbols
        life_symbols = set(LIFE_INSURANCE_STOCKS.keys())
        non_life_symbols = set(NON_LIFE_INSURANCE_STOCKS.keys())

        # Split based on symbol
        df_life = df[df['Symbol'].isin(life_symbols)].copy()
        df_non_life = df[df['Symbol'].isin(non_life_symbols)].copy()

        logger.info(f"Life Insurance: {len(df_life)} rows, {df_life['Symbol'].nunique()} stocks")
        logger.info(f"Non-Life Insurance: {len(df_non_life)} rows, {df_non_life['Symbol'].nunique()} stocks")

        return df_life, df_non_life

    def convert_and_save(self, df, sector_name):
        """Convert DataFrame to CSV and XLSX"""
        if df is None or len(df) == 0:
            logger.warning(f"No data for {sector_name}")
            return

        # Ensure Date column is datetime
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'])
            df = df.sort_values('Date')

        # Save CSV
        csv_path = self.csv_dir / f"{sector_name}_20years_daily.csv"
        df.to_csv(csv_path, index=False)
        logger.info(f"Saved CSV: {csv_path}")

        # Save XLSX
        xlsx_path = self.xlsx_dir / f"{sector_name}_20years_daily.xlsx"
        df.to_excel(xlsx_path, sheet_name='Data', index=False)
        logger.info(f"Saved XLSX: {xlsx_path}")

    def process_all_data(self):
        """Process and convert all stock data"""

        logger.info("=" * 60)
        logger.info("ORGANIZING ALL STOCK DATA")
        logger.info("=" * 60)

        # 1. ADBL
        logger.info("\n1. Processing ADBL...")
        df_adbl = self.load_existing_csv('ADBL_20years_daily.csv')
        self.convert_and_save(df_adbl, 'ADBL')

        # 2. Commercial Banks - Load NABIL as reference
        logger.info("\n2. Processing Commercial Banks...")
        df_nabil = self.load_existing_csv('NABIL_20years_daily.csv')
        if df_nabil is not None:
            self.convert_and_save(df_nabil, 'Commercial_Banks')
        else:
            logger.warning("NABIL data not found - skipping commercial banks")

        # 3. Telecom
        logger.info("\n3. Processing Telecom...")
        df_telecom = self.load_existing_csv('Telecom_Stocks_20years_daily.csv')
        self.convert_and_save(df_telecom, 'Telecom')

        # 4. Life Insurance & Non-Life Insurance
        logger.info("\n4. Processing Insurance (Life & Non-Life)...")
        result = self.split_insurance_data()
        if result:
            df_life, df_non_life = result
            self.convert_and_save(df_life, 'Life_Insurance')
            self.convert_and_save(df_non_life, 'Non_Life_Insurance')
        else:
            logger.warning("Insurance data not found - skipping")

        # 5. Finance
        logger.info("\n5. Processing Finance...")
        df_finance = self.load_existing_csv('Finance_Stocks_20years_daily.csv')
        self.convert_and_save(df_finance, 'Finance')

        # 6. Hydroelectricity
        logger.info("\n6. Processing Hydroelectricity...")
        df_hydro = self.load_existing_csv('Hydro_Stocks_20years_daily.csv')
        self.convert_and_save(df_hydro, 'Hydroelectricity')

        self.create_summary_report()

    def create_summary_report(self):
        """Create a summary report of all data"""
        logger.info("\n" + "=" * 60)
        logger.info("CREATING SUMMARY REPORT")
        logger.info("=" * 60)

        summary_data = []

        sectors = [
            'ADBL',
            'Commercial_Banks',
            'Telecom',
            'Life_Insurance',
            'Non_Life_Insurance',
            'Finance',
            'Hydroelectricity'
        ]

        for sector in sectors:
            csv_path = self.csv_dir / f"{sector}_20years_daily.csv"
            if csv_path.exists():
                df = pd.read_csv(csv_path)
                summary_data.append({
                    'Sector': sector,
                    'Total Records': len(df),
                    'Unique Stocks': df['Symbol'].nunique() if 'Symbol' in df.columns else 1,
                    'Date Range': f"{df['Date'].min()} to {df['Date'].max()}" if 'Date' in df.columns else 'N/A',
                    'CSV Path': str(csv_path),
                    'XLSX Path': str(self.xlsx_dir / f"{sector}_20years_daily.xlsx")
                })

        summary_df = pd.DataFrame(summary_data)
        summary_path = self.output_dir / 'SUMMARY.csv'
        summary_df.to_csv(summary_path, index=False)

        logger.info(f"\nSummary Report:")
        print(summary_df.to_string(index=False))
        logger.info(f"\nSummary saved to: {summary_path}")

        # Print portfolio initialization info
        print("\n" + "=" * 60)
        print("PORTFOLIO INITIALIZATION")
        print("=" * 60)
        print(f"Initial Capital: Rs 2,00,000 (2 Lakhs)")
        print(f"Total Sectors: {len(summary_data)}")
        print(f"Sectors: {', '.join([s['Sector'] for s in summary_data])}")
        print(f"\nAll data files are in:")
        print(f"  CSV Directory: {self.csv_dir}")
        print(f"  XLSX Directory: {self.xlsx_dir}")
        print("=" * 60)


def main():
    """Main execution"""
    organizer = StockDataOrganizer()
    organizer.process_all_data()
    logger.info("\n✓ All stock data organized successfully!")


if __name__ == '__main__':
    main()
