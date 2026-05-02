"""
=================================================
STOCK MARKET TREND ANALYSIS - PHASE 1
Data Collection & Setup Script
=================================================
Project  : Stock Market Analytics Dashboard
Tools    : Python, yfinance, pandas
Author   : Sathwika Podula
"""

import yfinance as yf
import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# STEP 1: Create Project Folder Structure
# ─────────────────────────────────────────────
folders = ['data', 'notebooks', 'sql', 'dashboard']
for folder in folders:
    os.makedirs(folder, exist_ok=True)
print("✅ Project folders created successfully!\n")


# ─────────────────────────────────────────────
# STEP 2: Define Stocks to Analyze
# ─────────────────────────────────────────────
# Mix of Indian (NSE) + US stocks
tickers = {
    'RELIANCE.NS': 'Reliance Industries',
    'TCS.NS'     : 'Tata Consultancy Services',
    'INFY.NS'    : 'Infosys',
    'AAPL'       : 'Apple Inc.',
    'GOOGL'      : 'Alphabet (Google)'
}

START_DATE = '2022-01-01'
END_DATE   = '2024-12-31'

print(f"📅 Fetching data from {START_DATE} to {END_DATE}")
print(f"📊 Stocks selected: {list(tickers.keys())}\n")


# ─────────────────────────────────────────────
# STEP 3: Download Stock Data using yfinance
# ─────────────────────────────────────────────
all_data = []

for ticker, name in tickers.items():
    print(f"⬇️  Downloading: {name} ({ticker})...")
    try:
        df = yf.download(ticker, start=START_DATE, end=END_DATE, progress=False)

        if df.empty:
            print(f"   ⚠️  No data found for {ticker}. Skipping.")
            continue

        # Flatten multi-level columns if present
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # Add identifier columns
        df['Ticker'] = ticker
        df['Company'] = name
        df.reset_index(inplace=True)  # make Date a column

        all_data.append(df)
        print(f"   ✅ {len(df)} rows downloaded for {name}")

    except Exception as e:
        print(f"   ❌ Error downloading {ticker}: {e}")

print()


# ─────────────────────────────────────────────
# STEP 4: Combine All Stock Data
# ─────────────────────────────────────────────
raw_df = pd.concat(all_data, ignore_index=True)

# Keep only relevant columns
raw_df = raw_df[['Date', 'Ticker', 'Company', 'Open', 'High', 'Low', 'Close', 'Volume']]

# Ensure Date is datetime
raw_df['Date'] = pd.to_datetime(raw_df['Date'])

# Sort by Date and Ticker
raw_df.sort_values(['Ticker', 'Date'], inplace=True)
raw_df.reset_index(drop=True, inplace=True)

print(f"📦 Total combined rows: {len(raw_df)}")
print(f"📌 Columns: {list(raw_df.columns)}\n")


# ─────────────────────────────────────────────
# STEP 5: Basic Data Quality Check
# ─────────────────────────────────────────────
print("🔍 DATA QUALITY REPORT")
print("=" * 40)
print(f"Total rows      : {len(raw_df)}")
print(f"Date range      : {raw_df['Date'].min().date()} → {raw_df['Date'].max().date()}")
print(f"Stocks included : {raw_df['Ticker'].nunique()}")
print(f"Missing values  :\n{raw_df.isnull().sum()}\n")

# Rows per stock
print("📈 Rows per stock:")
print(raw_df.groupby('Company')['Date'].count().to_string())
print()


# ─────────────────────────────────────────────
# STEP 6: Save Raw Data to CSV
# ─────────────────────────────────────────────
raw_path = 'data/raw_stock_data.csv'
raw_df.to_csv(raw_path, index=False)
print(f"💾 Raw data saved → {raw_path}")


# ─────────────────────────────────────────────
# STEP 7: Quick Preview
# ─────────────────────────────────────────────
print("\n📋 SAMPLE DATA (first 10 rows):")
print(raw_df.head(10).to_string(index=False))

print("\n📊 BASIC STATISTICS (Closing Price):")
print(raw_df.groupby('Company')['Close'].describe().round(2).to_string())

print("\n✅ Phase 1 Complete! Raw data saved to data/raw_stock_data.csv")
print("👉 Next: Run Phase 2 — Data Cleaning & Feature Engineering")
