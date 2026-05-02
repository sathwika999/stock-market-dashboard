"""
=================================================
STOCK MARKET TREND ANALYSIS - PHASE 3
SQL Analysis using SQLite
=================================================
Project  : Stock Market Analytics Dashboard
Tools    : Python, SQLite, pandas
Author   : Sathwika Podula
"""

import pandas as pd
import sqlite3
import os
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# STEP 1: Load Cleaned Data & Create Database
# ─────────────────────────────────────────────
df = pd.read_csv('data/cleaned_stock_data.csv')
df['Date'] = pd.to_datetime(df['Date'])

# Connect to SQLite database (creates file if not exists)
conn = sqlite3.connect('data/stocks.db')

# Save dataframe as SQL table
df.to_sql('stock_data', conn, if_exists='replace', index=False)

print("✅ Database created → data/stocks.db")
print(f"   Rows loaded: {len(df)}\n")


# ─────────────────────────────────────────────
# Helper function to run & display SQL queries
# ─────────────────────────────────────────────
def run_query(title, query):
    print(f"📌 {title}")
    print("-" * 55)
    result = pd.read_sql_query(query, conn)
    print(result.to_string(index=False))
    print()
    return result


# ─────────────────────────────────────────────
# STEP 2: SQL Queries
# ─────────────────────────────────────────────

# Q1: Average closing price per company
q1 = run_query(
    "Q1: Average Closing Price per Company",
    """
    SELECT Company,
           ROUND(AVG(Close), 2) AS Avg_Close,
           ROUND(MIN(Close), 2) AS Min_Close,
           ROUND(MAX(Close), 2) AS Max_Close
    FROM stock_data
    GROUP BY Company
    ORDER BY Avg_Close DESC
    """
)

# Q2: Monthly average closing price per company
q2 = run_query(
    "Q2: Monthly Average Closing Price (2024 only)",
    """
    SELECT Company,
           Year,
           Month,
           Month_Name,
           ROUND(AVG(Close), 2) AS Avg_Monthly_Close
    FROM stock_data
    WHERE Year = 2024
    GROUP BY Company, Year, Month, Month_Name
    ORDER BY Company, Month
    """
)

# Q3: Top 10 best performing days (highest daily return)
q3 = run_query(
    "Q3: Top 10 Best Single-Day Returns",
    """
    SELECT Date,
           Company,
           ROUND(Close, 2)        AS Close_Price,
           ROUND(Daily_Return, 2) AS Daily_Return_Pct
    FROM stock_data
    WHERE Daily_Return IS NOT NULL
    ORDER BY Daily_Return DESC
    LIMIT 10
    """
)

# Q4: Top 10 worst performing days (lowest daily return)
q4 = run_query(
    "Q4: Top 10 Worst Single-Day Returns",
    """
    SELECT Date,
           Company,
           ROUND(Close, 2)        AS Close_Price,
           ROUND(Daily_Return, 2) AS Daily_Return_Pct
    FROM stock_data
    WHERE Daily_Return IS NOT NULL
    ORDER BY Daily_Return ASC
    LIMIT 10
    """
)

# Q5: Most volatile days per company
q5 = run_query(
    "Q5: Top 5 Most Volatile Days per Company",
    """
    SELECT Company,
           Date,
           ROUND(Volatility_30d, 2) AS Volatility
    FROM stock_data
    WHERE Volatility_30d IS NOT NULL
    ORDER BY Volatility_30d DESC
    LIMIT 15
    """
)

# Q6: RSI Zone distribution (how often overbought vs oversold)
q6 = run_query(
    "Q6: RSI Zone Distribution per Company",
    """
    SELECT Company,
           RSI_Zone,
           COUNT(*) AS Days
    FROM stock_data
    WHERE RSI_Zone IS NOT NULL
    GROUP BY Company, RSI_Zone
    ORDER BY Company, RSI_Zone
    """
)

# Q7: Yearly performance summary
q7 = run_query(
    "Q7: Yearly Performance Summary",
    """
    SELECT Company,
           Year,
           ROUND(AVG(Close), 2)        AS Avg_Close,
           ROUND(AVG(Daily_Return), 3) AS Avg_Daily_Return,
           ROUND(AVG(Volatility_30d), 2) AS Avg_Volatility,
           ROUND(AVG(RSI), 2)          AS Avg_RSI
    FROM stock_data
    WHERE Daily_Return IS NOT NULL
    GROUP BY Company, Year
    ORDER BY Company, Year
    """
)

# Q8: Days when RSI was Oversold (potential buy signal)
q8 = run_query(
    "Q8: Oversold Days (RSI < 30) — Potential Buy Signals",
    """
    SELECT Company,
           Date,
           ROUND(Close, 2) AS Close_Price,
           ROUND(RSI, 2)   AS RSI_Value
    FROM stock_data
    WHERE RSI_Zone = 'Oversold'
    ORDER BY RSI ASC
    LIMIT 15
    """
)

# Q9: Quarterly avg returns
q9 = run_query(
    "Q9: Quarterly Average Returns per Company",
    """
    SELECT Company,
           Year,
           Quarter,
           ROUND(AVG(Daily_Return), 3) AS Avg_Daily_Return,
           COUNT(*)                     AS Trading_Days
    FROM stock_data
    WHERE Daily_Return IS NOT NULL
    GROUP BY Company, Year, Quarter
    ORDER BY Company, Year, Quarter
    """
)

# Q10: Final cumulative return comparison
q10 = run_query(
    "Q10: Final Cumulative Return (Best to Worst)",
    """
    SELECT Company,
           ROUND(MAX(Cumulative_Return), 2) AS Total_Return_Pct
    FROM stock_data
    GROUP BY Company
    ORDER BY Total_Return_Pct DESC
    """
)


# ─────────────────────────────────────────────
# STEP 3: Save All Query Results to CSV
# ─────────────────────────────────────────────
os.makedirs('sql', exist_ok=True)

q1.to_csv('sql/q1_avg_closing_price.csv',      index=False)
q2.to_csv('sql/q2_monthly_avg_2024.csv',        index=False)
q3.to_csv('sql/q3_best_days.csv',               index=False)
q4.to_csv('sql/q4_worst_days.csv',              index=False)
q5.to_csv('sql/q5_most_volatile.csv',           index=False)
q6.to_csv('sql/q6_rsi_zone_distribution.csv',  index=False)
q7.to_csv('sql/q7_yearly_summary.csv',          index=False)
q8.to_csv('sql/q8_oversold_days.csv',           index=False)
q9.to_csv('sql/q9_quarterly_returns.csv',       index=False)
q10.to_csv('sql/q10_cumulative_returns.csv',    index=False)

print("💾 All query results saved to sql/ folder!")

conn.close()

print("\n" + "=" * 55)
print("✅ Phase 3 Complete — SQL Analysis Done!")
print("   📁 Results saved in sql/ folder (10 CSV files)")
print("   👉 Next: Phase 4 — Power BI Dashboard")
print("=" * 55)
