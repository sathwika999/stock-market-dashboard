import pandas as pd

df = pd.read_csv('data/cleaned_stock_data.csv')
print("Columns found:")
print(df.columns.tolist())
print("\nFirst 2 rows:")
print(df.head(2))
