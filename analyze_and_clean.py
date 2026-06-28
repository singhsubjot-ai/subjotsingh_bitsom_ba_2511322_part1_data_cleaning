import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Read the raw data
print("Reading raw data...")
df_raw = pd.read_excel('data/raw_orders.xlsx')

# Display basic info
print("\n" + "="*80)
print("RAW DATA PREVIEW")
print("="*80)
print(f"\nShape: {df_raw.shape}")
print(f"\nColumns: {df_raw.columns.tolist()}")
print(f"\nFirst few rows:")
print(df_raw.head())
print(f"\nData types:")
print(df_raw.dtypes)
print(f"\nMissing values:")
print(df_raw.isnull().sum())
print(f"\nDuplicate rows: {df_raw.duplicated().sum()}")

# Save preview for analysis
print("\n" + "="*80)
print("DETAILED COLUMN ANALYSIS")
print("="*80)

for col in df_raw.columns:
    print(f"\n{col}:")
    print(f"  - Type: {df_raw[col].dtype}")
    print(f"  - Missing: {df_raw[col].isnull().sum()}")
    print(f"  - Unique: {df_raw[col].nunique()}")
    if df_raw[col].dtype == 'object':
        print(f"  - Sample values: {df_raw[col].dropna().unique()[:5].tolist()}")
