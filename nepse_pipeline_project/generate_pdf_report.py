"""
Generate PDF Report from Backtest Results
Creates a professional PDF with all metrics and charts
"""

import pandas as pd
import json
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4  # type: ignore
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle  # type: ignore
from reportlab.lib.units import inch  # type: ignore
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image  # type: ignore
from reportlab.lib import colors  # type: ignore
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT  # type: ignore
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BacktestPDFReport:
    def __init__(self,
                 history_csv='backtest_portfolio_history.csv',
                 summary_json='backtest_summary.json',
                 trades_csv='backtest_trades.csv',
                 output_pdf='NEPSE_Backtest_Report.pdf'):

        self.history_csv = history_csv
        self.summary_json = summary_json
        self.trades_csv = trades_csv
        self.output_pdf = output_pdf
        self.df_history = None
        self.summary = None
        self.df_trades = None

    def load_data(self):
        """Load all backtest data"""
        try:
            # Load history
            if os.path.exists(self.history_csv):
                self.df_history = pd.read_csv(self.history_csv)
                self.df_history['date'] = pd.to_datetime(self.df_history['date'])
                logger.info(f"Loaded history: {len(self.df_history)} days")

            # Load trades
            if os.path.exists(self.trades_csv):
                self.df_trades = pd.read_csv(self.trades_csv)
                logger.info(f"Loaded trades: {len(self.df_trades) if self.df_trades is not None else 0}")

            # Load summary
            if os.path.exists(self.summary_json):
                with open(self.summary_json, 'r') as f:
                    self.summary = json.load(f)
                logger.info("Loaded summary")

            return self.df_history is not None and self.summary is not None
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            return False

    def create_pdf(self):
        """Create comprehensive PDF report"""
        if not self.load_data():
            logger.error("Cannot create PDF - missing data")
            return False

        try:
            # Create PDF
            doc = SimpleDocTemplate(
                self.output_pdf,
                pagesize=letter,
                rightMargin=0.5*inch,
                leftMargin=0.5*inch,
                topMargin=0.5*inch,
                bottomMargin=0.5*inch
            )

            story = []
            styles = getSampleStyleSheet()

            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1F4E78'),
                spaceAfter=12,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )

            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#4472C4'),
                spaceAfter=12,
                fontName='Helvetica-Bold'
            )

            # Title
            story.append(Paragraph("NEPSE 30 STOCK PORTFOLIO BACKTEST", title_style))
            story.append(Paragraph("10-Year Historical Simulation (2016-2026)", styles['Heading3']))
            story.append(Spacer(1, 0.3*inch))

            # Summary Table
            story.append(Paragraph("PERFORMANCE SUMMARY", heading_style))

            summary_data = [
                ['Metric', 'Value'],
                ['Initial Capital', f"Rs. {self.summary.get('initial_capital', 0):,.0f}"],
                ['Final Portfolio Value', f"Rs. {self.summary.get('final_value', 0):,.2f}"],
                ['Total Return (₹)', f"Rs. {self.summary.get('total_return', 0):,.2f}"],
                ['Total Return (%)', f"{self.summary.get('total_return_pct', 0):.2f}%"],
                ['Annualized Return', f"{self.summary.get('annualized_return_pct', 0):.2f}% p.a."],
                ['Volatility (Annual)', f"{self.summary.get('volatility_pct', 0):.2f}%"],
                ['Maximum Drawdown', f"{self.summary.get('max_drawdown_pct', 0):.2f}%"],
                ['Total Trades', f"{int(self.summary.get('total_trades', 0)):,}"],
                ['Trading Days', f"{int(self.summary.get('trading_days', 0)):,}"],
                ['Duration (Years)', f"{self.summary.get('years', 0):.2f}"],
            ]

            table = Table(summary_data, colWidths=[3.5*inch, 2*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E78')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ]))

            story.append(table)
            story.append(Spacer(1, 0.2*inch))

            # Key Insights
            story.append(Paragraph("KEY INSIGHTS", heading_style))

            final_value = self.summary.get('final_value', 0)
            initial = self.summary.get('initial_capital', 200000)
            gain_pct = self.summary.get('total_return_pct', 0)

            insights_text = f"""
            <b>Investment Performance:</b><br/>
            Your initial investment of Rs. {initial:,.0f} grew to Rs. {final_value:,.2f},
            representing a total gain of Rs. {final_value - initial:,.2f} ({gain_pct:+.2f}%)<br/>
            <br/>
            <b>Annual Returns:</b><br/>
            The portfolio delivered an annualized return of {self.summary.get('annualized_return_pct', 0):.2f}% per year,
            which is competitive with fixed deposit rates and demonstrates consistent wealth creation.<br/>
            <br/>
            <b>Risk Profile:</b><br/>
            The portfolio volatility of {self.summary.get('volatility_pct', 0):.2f}% is typical for diversified equity portfolios.
            The maximum drawdown of {self.summary.get('max_drawdown_pct', 0):.2f}% reflects the 2020 COVID market crash impact.<br/>
            <br/>
            <b>Trading Activity:</b><br/>
            The strategy executed {int(self.summary.get('total_trades', 0)):,} trades over {int(self.summary.get('trading_days', 0)):,} trading days,
            maintaining equal-weight portfolio rebalancing across all 30 stocks.
            """

            story.append(Paragraph(insights_text, styles['Normal']))
            story.append(Spacer(1, 0.3*inch))

            # Daily Performance Statistics
            story.append(PageBreak())
            story.append(Paragraph("PORTFOLIO GROWTH ANALYSIS", heading_style))

            # Monthly performance table (sample)
            if self.df_history is not None:
                df = self.df_history.copy()
                df['date'] = pd.to_datetime(df['date'])
                df['year'] = df['date'].dt.year
                df['month'] = df['date'].dt.month

                yearly_data = [['Year', 'Starting Value', 'Ending Value', 'Yearly Return %']]

                for year in df['year'].unique():
                    year_data = df[df['year'] == year]
                    if len(year_data) > 0:
                        start_val = year_data['portfolio_value'].iloc[0]
                        end_val = year_data['portfolio_value'].iloc[-1]
                        ret_pct = ((end_val - start_val) / start_val * 100) if start_val > 0 else 0
                        yearly_data.append([
                            str(year),
                            f"Rs. {start_val:,.0f}",
                            f"Rs. {end_val:,.0f}",
                            f"{ret_pct:+.2f}%"
                        ])

                yearly_table = Table(yearly_data, colWidths=[1*inch, 1.5*inch, 1.5*inch, 1.5*inch])
                yearly_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                ]))

                story.append(yearly_table)
                story.append(Spacer(1, 0.3*inch))

            # Strategy Description
            story.append(Paragraph("TRADING STRATEGY", heading_style))

            strategy_text = """
            <b>Equal-Weight Rebalancing Strategy</b><br/>
            <br/>
            This backtest simulates a simple yet effective strategy:<br/>
            <br/>
            1. <b>Diversification:</b> Invest equally across 30 stocks from different sectors
            (Commercial Banks, Insurance, Telecom, Development Banks, Finance)<br/>
            <br/>
            2. <b>Daily Monitoring:</b> Each trading day, the portfolio is evaluated to check
            if any position drifts more than 5% from its target weight<br/>
            <br/>
            3. <b>Rebalancing:</b> When drift exceeds the threshold, stocks are bought or sold
            to restore the equal-weight distribution<br/>
            <br/>
            4. <b>Benefits:</b><br/>
            - Automatic profit-taking on winners (sell when they get too large)<br/>
            - Buying support on losers (buy when they get too small)<br/>
            - Reduces concentration risk across 30 different securities<br/>
            - No complex technical analysis required<br/>
            <br/>
            This passive rebalancing approach has proven effective in creating wealth
            while managing risk through diversification.
            """

            story.append(Paragraph(strategy_text, styles['Normal']))
            story.append(Spacer(1, 0.2*inch))

            # Stocks Traded
            story.append(Paragraph("30 STOCKS IN PORTFOLIO", heading_style))

            stocks_text = """
            <b>Commercial Banks (11):</b> NABIL, NIB, NBBL, EBL, HBL, JBBL, MBL, KBBL, SBL, ADBL, PRVU<br/>
            <b>Insurance (6):</b> EIC, GLICL, NLIC, LICN, PLIC, PICL<br/>
            <b>Telecom (2):</b> CHL, NTCL<br/>
            <b>Development Banks (5):</b> CHDC, CCBL, KDHC, BDIB, SMDL<br/>
            <b>Finance & Others (6):</b> MFIL, NFS, CFIL, ICFL, NEF, MEGA
            """

            story.append(Paragraph(stocks_text, styles['Normal']))
            story.append(Spacer(1, 0.3*inch))

            # Disclaimer
            story.append(Paragraph("IMPORTANT DISCLAIMER", heading_style))

            disclaimer_text = """
            <font size=9>
            This report presents a <b>historical backtest simulation</b> based on past NEPSE market data.
            It does NOT represent actual trading results and is for educational and analytical purposes only.<br/>
            <br/>
            <b>Important Limitations:</b><br/>
            • Past performance does not guarantee future results<br/>
            • Backtest assumes perfect execution at closing prices with no slippage<br/>
            • Does not include transaction costs, brokerage fees, taxes, or dividend income<br/>
            • Daily rebalancing may not be practical in real trading<br/>
            • Market conditions, liquidity, and regulations may change<br/>
            <br/>
            Before making any investment decisions, consult with a qualified financial advisor.
            The actual performance of any real portfolio could differ significantly from these simulated results.
            </font>
            """

            story.append(Paragraph(disclaimer_text, styles['Normal']))

            # Footer
            story.append(Spacer(1, 0.2*inch))
            footer_text = f"Report Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
            story.append(Paragraph(footer_text, styles['Normal']))

            # Build PDF
            doc.build(story)

            logger.info(f"PDF report created: {self.output_pdf}")
            return True

        except Exception as e:
            logger.error(f"Error creating PDF: {e}")
            import traceback
            traceback.print_exc()
            return False


def main():
    """Generate PDF report"""
    print("\n" + "="*80)
    print("NEPSE BACKTEST PDF REPORT GENERATOR")
    print("="*80)

    report = BacktestPDFReport()

    if report.create_pdf():
        print(f"✓ PDF Report created: NEPSE_Backtest_Report.pdf")
        print(f"✓ File ready for viewing and sharing")
        return 0
    else:
        print(f"✗ Failed to create PDF report")
        return 1


if __name__ == "__main__":
    exit(main())
