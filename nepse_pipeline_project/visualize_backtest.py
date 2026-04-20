"""
Visualize backtesting results
"""

import pandas as pd
import matplotlib.pyplot as plt
import json
import numpy as np

def create_visualizations():
    """Create charts for portfolio performance"""

    # Load data
    df = pd.read_csv('backtest_portfolio_history.csv')
    df['date'] = pd.to_datetime(df['date'])

    with open('backtest_summary.json') as f:
        summary = json.load(f)

    # Create figure with subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('NEPSE 30 Stock Portfolio - 10 Year Backtest', fontsize=16, fontweight='bold')

    # 1. Portfolio Value Over Time
    ax1 = axes[0, 0]
    ax1.plot(df['date'], df['portfolio_value'], linewidth=2, color='#366092')
    ax1.axhline(y=summary['initial_capital'], color='r', linestyle='--', label='Initial Capital')
    ax1.fill_between(df['date'], summary['initial_capital'], df['portfolio_value'],
                      where=(df['portfolio_value'] >= summary['initial_capital']),
                      color='green', alpha=0.1, label='Gains')
    ax1.fill_between(df['date'], summary['initial_capital'], df['portfolio_value'],
                      where=(df['portfolio_value'] < summary['initial_capital']),
                      color='red', alpha=0.1, label='Losses')
    ax1.set_title('Portfolio Value Over Time', fontweight='bold')
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Portfolio Value (Rs.)')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'Rs. {int(x/1000)}K'))

    # 2. Daily Returns Distribution
    ax2 = axes[0, 1]
    daily_returns = df['portfolio_value'].pct_change() * 100
    ax2.hist(daily_returns.dropna(), bins=50, color='#366092', alpha=0.7, edgecolor='black')
    ax2.axvline(x=daily_returns.mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {daily_returns.mean():.3f}%')
    ax2.set_title('Daily Returns Distribution', fontweight='bold')
    ax2.set_xlabel('Daily Return (%)')
    ax2.set_ylabel('Frequency')
    ax2.legend()
    ax2.grid(True, alpha=0.3, axis='y')

    # 3. Cumulative Return %
    ax3 = axes[1, 0]
    cumulative_returns = ((df['portfolio_value'] - summary['initial_capital']) / summary['initial_capital']) * 100
    ax3.plot(df['date'], cumulative_returns, linewidth=2, color='#27ae60')
    ax3.fill_between(df['date'], 0, cumulative_returns, where=(cumulative_returns >= 0),
                      color='green', alpha=0.2, label='Positive')
    ax3.fill_between(df['date'], 0, cumulative_returns, where=(cumulative_returns < 0),
                      color='red', alpha=0.2, label='Negative')
    ax3.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax3.set_title('Cumulative Return Over Time', fontweight='bold')
    ax3.set_xlabel('Date')
    ax3.set_ylabel('Return (%)')
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # 4. Performance Metrics
    ax4 = axes[1, 1]
    ax4.axis('off')

    metrics_text = f"""
PERFORMANCE METRICS

Initial Capital:        Rs. {summary['initial_capital']:,.0f}
Final Value:            Rs. {summary['final_value']:,.0f}
Total Profit:           Rs. {summary['total_return']:,.0f}

Return:                 {summary['total_return_pct']:.2f}%
Annualized Return:      {summary['annualized_return_pct']:.2f}%
Volatility (Annual):    {summary['volatility_pct']:.2f}%

Max Drawdown:           {summary['max_drawdown_pct']:.2f}%
Total Trades:           {int(summary['total_trades']):,}
Trading Days:           {int(summary['trading_days']):,}

Duration:               {summary['years']:.2f} years
Sharpe Ratio (est.):    {(summary['annualized_return_pct'] / summary['volatility_pct']):.2f}
    """

    ax4.text(0.1, 0.5, metrics_text, fontsize=11, family='monospace',
            verticalalignment='center', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    plt.tight_layout()
    plt.savefig('backtest_performance.png', dpi=300, bbox_inches='tight')
    print("✅ Chart saved: backtest_performance.png")
    plt.close()

    # Create monthly heatmap
    fig, ax = plt.subplots(figsize=(14, 8))

    df['year_month'] = df['date'].dt.to_period('M')
    monthly = df.groupby('year_month')['portfolio_value'].last()
    monthly_returns = monthly.pct_change() * 100

    # Create pivot table for heatmap
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    pivot_data = df.pivot_table(values='portfolio_value', index='month', columns='year', aggfunc='last')

    # Calculate returns
    monthly_ret_matrix = pivot_data.pct_change() * 100

    # Plot heatmap
    im = ax.imshow(monthly_ret_matrix.iloc[1:], cmap='RdYlGn', aspect='auto', vmin=-10, vmax=10)

    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    ax.set_yticks(range(len(months)-1))
    ax.set_yticklabels(months[1:])
    ax.set_xticks(range(len(pivot_data.columns)))
    ax.set_xticklabels(pivot_data.columns)
    ax.set_title('Monthly Returns Heatmap (%)', fontweight='bold', fontsize=14)
    ax.set_xlabel('Year')
    ax.set_ylabel('Month')

    plt.colorbar(im, ax=ax, label='Return (%)')
    plt.tight_layout()
    plt.savefig('monthly_returns_heatmap.png', dpi=300, bbox_inches='tight')
    print("✅ Chart saved: monthly_returns_heatmap.png")
    plt.close()


if __name__ == "__main__":
    create_visualizations()
    print("\n✅ All visualizations created!")
