"""
=================================================
STOCK MARKET TREND ANALYSIS - PHASE 2 FIX
Charts Generation (run after phase2 main script)
=================================================
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

# Load the already-saved cleaned data
df = pd.read_csv('data/cleaned_stock_data.csv')
df['Date'] = pd.to_datetime(df['Date'])

print("✅ Cleaned data loaded!")
print(f"   Rows: {len(df)} | Columns: {list(df.columns)}\n")

os.makedirs('notebooks', exist_ok=True)

colors = {
    'AAPL'        : '#555555',
    'GOOGL'       : '#4285F4',
    'RELIANCE.NS' : '#FF6600',
    'TCS.NS'      : '#0066CC',
    'INFY.NS'     : '#007A3D'
}

# Chart 1: Closing Price Over Time
plt.figure(figsize=(14, 6))
for ticker in df['Ticker'].unique():
    grp = df[df['Ticker'] == ticker]
    plt.plot(grp['Date'], grp['Close'],
             label=grp['Company'].iloc[0],
             color=colors.get(ticker, 'gray'), linewidth=1.5)
plt.title('Stock Closing Prices (2022–2024)', fontsize=15, fontweight='bold')
plt.xlabel('Date')
plt.ylabel('Price')
plt.legend()
plt.tight_layout()
plt.savefig('notebooks/chart1_closing_prices.png', dpi=150)
plt.close()
print("✅ Chart 1 saved: closing prices")

# Chart 2: Cumulative Returns
plt.figure(figsize=(14, 6))
for ticker in df['Ticker'].unique():
    grp = df[df['Ticker'] == ticker]
    plt.plot(grp['Date'], grp['Cumulative_Return'],
             label=grp['Company'].iloc[0],
             color=colors.get(ticker, 'gray'), linewidth=1.5)
plt.axhline(0, color='black', linestyle='--', linewidth=0.8)
plt.title('Cumulative Returns % (2022–2024)', fontsize=15, fontweight='bold')
plt.xlabel('Date')
plt.ylabel('Cumulative Return (%)')
plt.legend()
plt.tight_layout()
plt.savefig('notebooks/chart2_cumulative_returns.png', dpi=150)
plt.close()
print("✅ Chart 2 saved: cumulative returns")

# Chart 3: Volatility
plt.figure(figsize=(14, 5))
for ticker in df['Ticker'].unique():
    grp = df[df['Ticker'] == ticker]
    plt.plot(grp['Date'], grp['Volatility_30d'],
             label=grp['Company'].iloc[0],
             color=colors.get(ticker, 'gray'), linewidth=1.2)
plt.title('30-Day Rolling Volatility (2022–2024)', fontsize=15, fontweight='bold')
plt.xlabel('Date')
plt.ylabel('Volatility')
plt.legend()
plt.tight_layout()
plt.savefig('notebooks/chart3_volatility.png', dpi=150)
plt.close()
print("✅ Chart 3 saved: volatility")

# Chart 4: Correlation Heatmap
pivot = df.pivot_table(index='Date', columns='Company', values='Daily_Return')
plt.figure(figsize=(8, 6))
sns.heatmap(pivot.corr(), annot=True, fmt='.2f', cmap='coolwarm',
            linewidths=0.5, square=True)
plt.title('Correlation of Daily Returns', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('notebooks/chart4_correlation_heatmap.png', dpi=150)
plt.close()
print("✅ Chart 4 saved: correlation heatmap")

print("\n" + "=" * 50)
print("✅ All charts saved in notebooks/ folder!")
print("   👉 Next: Run Phase 3 — SQL Analysis")
print("=" * 50)
