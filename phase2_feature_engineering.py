"""
=================================================
STOCK MARKET TREND ANALYSIS - PHASE 2
Data Cleaning & Feature Engineering
=================================================
Project  : Stock Market Analytics Dashboard
Tools    : Python, pandas, numpy
Author   : Sathwika Podula
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# STEP 1: Load Raw Data
# ─────────────────────────────────────────────
df = pd.read_csv('data/raw_stock_data.csv')
df['Date'] = pd.to_datetime(df['Date'])
df.sort_values(['Ticker', 'Date'], inplace=True)
df.reset_index(drop=True, inplace=True)

print("✅ Raw data loaded!")
print(f"   Rows: {len(df)} | Stocks: {df['Ticker'].nunique()}\n")


# ─────────────────────────────────────────────
# STEP 2: Data Cleaning
# ─────────────────────────────────────────────

# Fill any missing values per stock (forward fill)
df['Close'] = df.groupby('Ticker')['Close'].ffill()
df['Volume'] = df.groupby('Ticker')['Volume'].ffill()

# Remove duplicates
df.drop_duplicates(subset=['Date', 'Ticker'], inplace=True)

# Add time columns (useful for Power BI slicers)
df['Year']    = df['Date'].dt.year
df['Month']   = df['Date'].dt.month
df['Quarter'] = df['Date'].dt.quarter
df['Month_Name'] = df['Date'].dt.strftime('%b')  # Jan, Feb...
df['Weekday'] = df['Date'].dt.day_name()

print("✅ Data cleaned & time columns added!\n")


# ─────────────────────────────────────────────
# STEP 3: Feature Engineering
# ─────────────────────────────────────────────
print("⚙️  Engineering features per stock...")

def add_features(group):
    group = group.copy().sort_values('Date')

    # --- Moving Averages ---
    group['MA_20'] = group['Close'].rolling(window=20).mean()
    group['MA_50'] = group['Close'].rolling(window=50).mean()

    # --- Daily Return (%) ---
    group['Daily_Return'] = group['Close'].pct_change() * 100

    # --- Cumulative Return (%) ---
    group['Cumulative_Return'] = (
        (group['Close'] / group['Close'].iloc[0]) - 1
    ) * 100

    # --- Volatility (30-day rolling std of daily returns) ---
    group['Volatility_30d'] = group['Daily_Return'].rolling(30).std()

    # --- RSI (Relative Strength Index - 14 day) ---
    delta = group['Close'].diff()
    gain  = delta.where(delta > 0, 0).rolling(14).mean()
    loss  = -delta.where(delta < 0, 0).rolling(14).mean()
    rs    = gain / loss
    group['RSI'] = 100 - (100 / (1 + rs))

    # --- Bollinger Bands ---
    group['BB_Mid']   = group['Close'].rolling(20).mean()
    group['BB_Upper'] = group['BB_Mid'] + 2 * group['Close'].rolling(20).std()
    group['BB_Lower'] = group['BB_Mid'] - 2 * group['Close'].rolling(20).std()

    # --- Price vs MA Signal ---
    group['Signal'] = np.where(
        group['Close'] > group['MA_20'], 'Above MA20',
        np.where(group['Close'] < group['MA_20'], 'Below MA20', 'At MA20')
    )

    # --- RSI Zone ---
    group['RSI_Zone'] = pd.cut(
        group['RSI'],
        bins=[0, 30, 70, 100],
        labels=['Oversold', 'Neutral', 'Overbought']
    )

    return group

# Apply to each stock
df = df.groupby('Ticker', group_keys=False).apply(add_features)
df.reset_index(drop=True, inplace=True)

print("✅ Features added successfully!\n")
print("📌 New columns:", [c for c in df.columns if c not in
      ['Date','Ticker','Company','Open','High','Low','Close','Volume']])


# ─────────────────────────────────────────────
# STEP 4: Summary Statistics
# ─────────────────────────────────────────────
print("\n📊 FEATURE SUMMARY PER STOCK:")
print("=" * 55)
summary = df.groupby('Company').agg(
    Avg_Close        = ('Close',           'mean'),
    Max_Close        = ('Close',           'max'),
    Min_Close        = ('Close',           'min'),
    Avg_Daily_Return = ('Daily_Return',    'mean'),
    Avg_Volatility   = ('Volatility_30d',  'mean'),
    Avg_RSI          = ('RSI',             'mean'),
    Total_CumReturn  = ('Cumulative_Return','last')
).round(2)

print(summary.to_string())


# ─────────────────────────────────────────────
# STEP 5: Save Cleaned Data
# ─────────────────────────────────────────────
out_path = 'data/cleaned_stock_data.csv'
df.to_csv(out_path, index=False)
print(f"\n💾 Cleaned data saved → {out_path}")
print(f"   Total rows: {len(df)} | Columns: {len(df.columns)}\n")


# ─────────────────────────────────────────────
# STEP 6: Quick Visualizations (saved as PNG)
# ─────────────────────────────────────────────
print("🎨 Generating charts...\n")
import os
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
for ticker, grp in df.groupby('Ticker'):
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
print("   ✅ Chart 1 saved: closing prices")

# Chart 2: Cumulative Returns
plt.figure(figsize=(14, 6))
for ticker, grp in df.groupby('Ticker'):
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
print("   ✅ Chart 2 saved: cumulative returns")

# Chart 3: Volatility Comparison
plt.figure(figsize=(14, 5))
for ticker, grp in df.groupby('Ticker'):
    plt.plot(grp['Date'], grp['Volatility_30d'],
             label=grp['Company'].iloc[0],
             color=colors.get(ticker, 'gray'), linewidth=1.2)
plt.title('30-Day Rolling Volatility (2022–2024)', fontsize=15, fontweight='bold')
plt.xlabel('Date')
plt.ylabel('Volatility (Std Dev of Daily Returns)')
plt.legend()
plt.tight_layout()
plt.savefig('notebooks/chart3_volatility.png', dpi=150)
plt.close()
print("   ✅ Chart 3 saved: volatility")

# Chart 4: Correlation Heatmap of Daily Returns
pivot = df.pivot_table(index='Date', columns='Company', values='Daily_Return')
plt.figure(figsize=(8, 6))
sns.heatmap(pivot.corr(), annot=True, fmt='.2f', cmap='coolwarm',
            linewidths=0.5, square=True)
plt.title('Correlation of Daily Returns', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('notebooks/chart4_correlation_heatmap.png', dpi=150)
plt.close()
print("   ✅ Chart 4 saved: correlation heatmap")


# ─────────────────────────────────────────────
# DONE
# ─────────────────────────────────────────────
print("\n" + "=" * 55)
print("✅ Phase 2 Complete!")
print("   📁 Cleaned data  → data/cleaned_stock_data.csv")
print("   📊 Charts saved  → notebooks/chart1 to chart4")
print("   👉 Next: Run Phase 3 — SQL Analysis")
print("=" * 55)
