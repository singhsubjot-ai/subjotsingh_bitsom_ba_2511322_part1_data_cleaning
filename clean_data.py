import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Initialize tracking lists
issues_log = []
cleaning_actions = []
business_rules = []

# Read the raw data
print("Step 1: Reading raw data...")
df = pd.read_excel('data/raw_orders.xlsx')
original_shape = df.shape
print(f"Original shape: {original_shape}")

# Create a copy for cleaning
df_cleaned = df.copy()

# ============================================================================
# TASK 2: CLEAN TEXT FIELDS
# ============================================================================
print("\nStep 2: Cleaning text fields...")

text_fields = ['customer_name', 'segment', 'region', 'state', 'city',
               'category', 'sub_category', 'ship_mode', 'payment_status', 'order_status']

for field in text_fields:
    if field in df_cleaned.columns:
        # Store original values for comparison
        original_nulls = df_cleaned[field].isnull().sum()

        # Clean text: strip, remove extra spaces, standardize case
        df_cleaned[field] = df_cleaned[field].astype(str)
        df_cleaned[field] = df_cleaned[field].str.strip()
        df_cleaned[field] = df_cleaned[field].str.replace(r'\s+', ' ', regex=True)

        # Standardize case (Title Case for names, Upper for codes)
        if field in ['customer_name', 'state', 'city']:
            df_cleaned[field] = df_cleaned[field].str.title()
        elif field in ['segment', 'region', 'category', 'sub_category', 'ship_mode',
                       'payment_status', 'order_status']:
            df_cleaned[field] = df_cleaned[field].str.title()

        # Remove special characters where not needed
        df_cleaned[field] = df_cleaned[field].str.replace(r'[^\w\s-]', '', regex=True)

        # Handle 'nan' strings
        df_cleaned.loc[df_cleaned[field] == 'Nan', field] = np.nan

        cleaning_actions.append(f"Cleaned {field}: stripped spaces, standardized case, removed special chars")

print("Text fields cleaned.")

# ============================================================================
# TASK 3: CLEAN AND VALIDATE DATES
# ============================================================================
print("\nStep 3: Cleaning and validating dates...")

def parse_date(date_str):
    """Parse various date formats"""
    if pd.isna(date_str):
        return np.nan

    date_str = str(date_str).strip()

    # Try multiple date formats
    formats = [
        '%d %b %Y',  # 21 Jul 2024
        '%m/%d/%Y',  # 08/31/2024
        '%d-%m-%Y',  # 28-11-2024
        '%Y-%m-%d',  # 2024-07-21
        '%d/%m/%Y',  # 21/07/2024
        '%m-%d-%Y',  # 08-31-2024
    ]

    for fmt in formats:
        try:
            return pd.to_datetime(date_str, format=fmt)
        except:
            continue

    # If no format works, try pandas auto-parse
    try:
        return pd.to_datetime(date_str)
    except:
        return np.nan

# Parse dates
df_cleaned['order_date_parsed'] = df_cleaned['order_date'].apply(parse_date)
df_cleaned['ship_date_parsed'] = df_cleaned['ship_date'].apply(parse_date)

# Check for invalid dates
invalid_order_dates = df_cleaned['order_date_parsed'].isnull().sum()
invalid_ship_dates = df_cleaned['ship_date_parsed'].isnull().sum()

if invalid_order_dates > 0:
    issues_log.append(f"Found {invalid_order_dates} invalid order dates")
if invalid_ship_dates > 0:
    issues_log.append(f"Found {invalid_ship_dates} invalid ship dates")

# Calculate shipping delay
df_cleaned['shipping_delay_days'] = (df_cleaned['ship_date_parsed'] - df_cleaned['order_date_parsed']).dt.days

# Check for ship dates before order dates
invalid_shipping = df_cleaned['shipping_delay_days'] < 0
invalid_shipping_count = invalid_shipping.sum()
if invalid_shipping_count > 0:
    issues_log.append(f"Found {invalid_shipping_count} records where ship_date is before order_date")
    df_cleaned.loc[invalid_shipping, 'data_quality_flag'] = 'Invalid: Ship before Order'

# Replace original dates with parsed ones
df_cleaned['order_date'] = df_cleaned['order_date_parsed']
df_cleaned['ship_date'] = df_cleaned['ship_date_parsed']
df_cleaned.drop(['order_date_parsed', 'ship_date_parsed'], axis=1, inplace=True)

cleaning_actions.append("Parsed and validated dates, calculated shipping_delay_days")

print(f"Dates cleaned. Found {invalid_shipping_count} invalid shipping records.")

# ============================================================================
# TASK 4: HANDLE DUPLICATES
# ============================================================================
print("\nStep 4: Handling duplicates...")

# Find exact duplicates
exact_duplicates = df_cleaned.duplicated(keep='first')
exact_dup_count = exact_duplicates.sum()
print(f"Found {exact_dup_count} exact duplicate rows")

# Find duplicate order IDs
duplicate_order_ids = df_cleaned[df_cleaned.duplicated(subset=['order_id'], keep=False)]
dup_order_id_count = duplicate_order_ids['order_id'].nunique()
print(f"Found {dup_order_id_count} duplicate order IDs")

# Store duplicate info for reporting
duplicate_info = {
    'exact_duplicates': exact_dup_count,
    'duplicate_order_ids': dup_order_id_count,
    'duplicate_order_id_list': duplicate_order_ids[['order_id', 'order_date', 'customer_name', 'sales']].copy()
}

# Remove exact duplicates
df_cleaned = df_cleaned[~exact_duplicates]
cleaning_actions.append(f"Removed {exact_dup_count} exact duplicate rows")

# Flag conflicting duplicates (same order_id, different data)
df_cleaned['is_duplicate_order_id'] = df_cleaned.duplicated(subset=['order_id'], keep=False)
conflicting_duplicates = df_cleaned[df_cleaned['is_duplicate_order_id'] == True]
if len(conflicting_duplicates) > 0:
    issues_log.append(f"Flagged {len(conflicting_duplicates)} records with duplicate order_ids for review")

print(f"Duplicates handled. Removed {exact_dup_count} exact duplicates.")

# ============================================================================
# TASK 5: APPLY BUSINESS RULES
# ============================================================================
print("\nStep 5: Applying business rules...")

# Initialize data quality flag
if 'data_quality_flag' not in df_cleaned.columns:
    df_cleaned['data_quality_flag'] = 'Clean'

# Rule 1: Missing region
missing_region = df_cleaned['region'].isnull()
missing_region_count = missing_region.sum()
if missing_region_count > 0:
    df_cleaned.loc[missing_region, 'region'] = 'Unknown'
    df_cleaned.loc[missing_region, 'data_quality_flag'] = 'Warning: Missing Region'
    issues_log.append(f"Filled {missing_region_count} missing regions with 'Unknown'")
    business_rules.append("Missing region → Fill as 'Unknown' and flag")

# Rule 2: Missing ship_mode
missing_ship_mode = df_cleaned['ship_mode'].isnull()
missing_ship_mode_count = missing_ship_mode.sum()
if missing_ship_mode_count > 0:
    df_cleaned.loc[missing_ship_mode, 'ship_mode'] = 'Unknown'
    df_cleaned.loc[missing_ship_mode & (df_cleaned['data_quality_flag'] == 'Clean'), 'data_quality_flag'] = 'Warning: Missing Ship Mode'
    issues_log.append(f"Filled {missing_ship_mode_count} missing ship_mode with 'Unknown'")
    business_rules.append("Missing ship_mode → Fill as 'Unknown' and flag")

# Rule 3: Clean discount field
print("  Cleaning discount field...")
df_cleaned['discount_original'] = df_cleaned['discount'].copy()

# Convert discount to numeric
df_cleaned['discount'] = pd.to_numeric(df_cleaned['discount'], errors='coerce')

# Missing discount - treat as 0 if sales fields are valid
missing_discount = df_cleaned['discount'].isnull()
missing_discount_count = missing_discount.sum()
valid_sales_mask = (df_cleaned['sales'] > 0) & (df_cleaned['quantity'] > 0)
df_cleaned.loc[missing_discount & valid_sales_mask, 'discount'] = 0
df_cleaned.loc[missing_discount & valid_sales_mask, 'cleaned_discount'] = 0
issues_log.append(f"Filled {missing_discount_count} missing discounts with 0 (where sales valid)")
business_rules.append("Missing discount → Treat as 0 if sales fields valid")

# Rule 4: Negative discount
negative_discount = df_cleaned['discount'] < 0
negative_discount_count = negative_discount.sum()
if negative_discount_count > 0:
    df_cleaned.loc[negative_discount, 'data_quality_flag'] = 'Invalid: Negative Discount'
    issues_log.append(f"Flagged {negative_discount_count} records with negative discount")
    business_rules.append("Negative discount → Flag as invalid")

# Rule 5: Discount above allowed range (assuming max 100%)
high_discount = df_cleaned['discount'] > 1.0
high_discount_count = high_discount.sum()
if high_discount_count > 0:
    df_cleaned.loc[high_discount, 'data_quality_flag'] = 'Invalid: Discount > 100%'
    issues_log.append(f"Flagged {high_discount_count} records with discount > 100%")
    business_rules.append("Discount > 100% → Flag as invalid")

# Create cleaned_discount
df_cleaned['cleaned_discount'] = df_cleaned['discount'].fillna(0)

# Rule 6: Order status rules
cancelled_orders = df_cleaned['order_status'].str.lower().str.contains('cancel', na=False)
failed_payments = df_cleaned['payment_status'].str.lower().str.contains('fail', na=False)
refunded_orders = df_cleaned['order_status'].str.lower().str.contains('refund', na=False)

business_rules.append("Cancelled orders → Excluded from completed sales summary")
business_rules.append("Failed payments → Excluded from completed sales summary")
business_rules.append("Refunded orders → Separately summarized")

print("Business rules applied.")

# ============================================================================
# TASK 6: CREATE CALCULATED COLUMNS
# ============================================================================
print("\nStep 6: Creating calculated columns...")

# calculated_sales = quantity * unit_price * (1 - cleaned_discount)
df_cleaned['calculated_sales'] = df_cleaned['quantity'] * df_cleaned['unit_price'] * (1 - df_cleaned['cleaned_discount'])

# calculated_profit = calculated_sales - cost
df_cleaned['calculated_profit'] = df_cleaned['calculated_sales'] - df_cleaned['cost']

# profit_margin = profit / sales (handle division by zero)
df_cleaned['profit_margin'] = np.where(
    df_cleaned['calculated_sales'] != 0,
    df_cleaned['calculated_profit'] / df_cleaned['calculated_sales'],
    0
)

# Extract order month and year
df_cleaned['order_month'] = df_cleaned['order_date'].dt.month_name()
df_cleaned['order_year'] = df_cleaned['order_date'].dt.year

# Check for calculation mismatches
sales_mismatch = abs(df_cleaned['calculated_sales'] - df_cleaned['sales']) > 0.01
sales_mismatch_count = sales_mismatch.sum()
if sales_mismatch_count > 0:
    issues_log.append(f"Found {sales_mismatch_count} records with sales calculation mismatch")
    df_cleaned.loc[sales_mismatch & (df_cleaned['data_quality_flag'] == 'Clean'), 'data_quality_flag'] = 'Warning: Sales Mismatch'

profit_mismatch = abs(df_cleaned['calculated_profit'] - df_cleaned['profit']) > 0.01
profit_mismatch_count = profit_mismatch.sum()
if profit_mismatch_count > 0:
    issues_log.append(f"Found {profit_mismatch_count} records with profit calculation mismatch")

cleaning_actions.append("Created calculated columns: calculated_sales, calculated_profit, profit_margin, order_month, order_year")

print(f"Calculated columns created. Found {sales_mismatch_count} sales mismatches, {profit_mismatch_count} profit mismatches.")

# ============================================================================
# SAVE CLEANED DATA
# ============================================================================
print("\nStep 7: Saving cleaned data...")

# Reorder columns for better readability
column_order = [
    'order_id', 'order_date', 'ship_date', 'shipping_delay_days',
    'customer_id', 'customer_name', 'segment', 'region', 'state', 'city',
    'category', 'sub_category', 'product_name',
    'ship_mode', 'quantity', 'unit_price',
    'discount_original', 'cleaned_discount',
    'sales', 'calculated_sales',
    'cost', 'profit', 'calculated_profit', 'profit_margin',
    'payment_status', 'order_status',
    'order_month', 'order_year',
    'data_quality_flag', 'is_duplicate_order_id'
]

# Add any missing columns to the end
for col in df_cleaned.columns:
    if col not in column_order:
        column_order.append(col)

# Reorder
df_cleaned = df_cleaned[[col for col in column_order if col in df_cleaned.columns]]

# Save cleaned data
df_cleaned.to_excel('data/cleaned_orders.xlsx', index=False)
print(f"Cleaned data saved: {df_cleaned.shape}")

# ============================================================================
# TASK 7: CREATE DATA QUALITY REPORT
# ============================================================================
print("\nStep 8: Creating data quality report...")

with pd.ExcelWriter('outputs/data_quality_report.xlsx', engine='xlsxwriter') as writer:

    # Sheet 1: Summary
    summary_data = {
        'Metric': [
            'Original Record Count',
            'Final Record Count',
            'Records Removed',
            'Clean Records',
            'Records with Warnings',
            'Invalid Records',
            'Exact Duplicates Removed',
            'Duplicate Order IDs Found'
        ],
        'Value': [
            original_shape[0],
            df_cleaned.shape[0],
            original_shape[0] - df_cleaned.shape[0],
            (df_cleaned['data_quality_flag'] == 'Clean').sum(),
            df_cleaned['data_quality_flag'].str.contains('Warning', na=False).sum(),
            df_cleaned['data_quality_flag'].str.contains('Invalid', na=False).sum(),
            exact_dup_count,
            dup_order_id_count
        ]
    }
    pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)

    # Sheet 2: Missing Values
    missing_data = pd.DataFrame({
        'Column': df.columns,
        'Missing Count': [df[col].isnull().sum() for col in df.columns],
        'Missing Percentage': [f"{(df[col].isnull().sum() / len(df) * 100):.2f}%" for col in df.columns]
    })
    missing_data = missing_data[missing_data['Missing Count'] > 0]
    missing_data.to_excel(writer, sheet_name='Missing Values', index=False)

    # Sheet 3: Duplicate Summary
    dup_summary = pd.DataFrame({
        'Duplicate Type': ['Exact Duplicates', 'Duplicate Order IDs'],
        'Count': [exact_dup_count, dup_order_id_count],
        'Action Taken': ['Removed', 'Flagged for review']
    })
    dup_summary.to_excel(writer, sheet_name='Duplicates', index=False)

    # Sheet 4: Invalid Discounts
    invalid_discounts = df_cleaned[
        (df_cleaned['cleaned_discount'] < 0) | (df_cleaned['cleaned_discount'] > 1.0)
    ][['order_id', 'cleaned_discount', 'sales', 'data_quality_flag']]
    if len(invalid_discounts) > 0:
        invalid_discounts.to_excel(writer, sheet_name='Invalid Discounts', index=False)

    # Sheet 5: Date Issues
    date_issues = df_cleaned[df_cleaned['shipping_delay_days'] < 0][
        ['order_id', 'order_date', 'ship_date', 'shipping_delay_days', 'data_quality_flag']
    ]
    if len(date_issues) > 0:
        date_issues.to_excel(writer, sheet_name='Date Issues', index=False)

    # Sheet 6: Order Status Issues
    order_status_summary = df_cleaned['order_status'].value_counts().reset_index()
    order_status_summary.columns = ['Order Status', 'Count']
    order_status_summary.to_excel(writer, sheet_name='Order Status', index=False)

    # Sheet 7: Calculation Mismatches
    calc_mismatches = df_cleaned[sales_mismatch | profit_mismatch][
        ['order_id', 'sales', 'calculated_sales', 'profit', 'calculated_profit', 'data_quality_flag']
    ]
    if len(calc_mismatches) > 0:
        calc_mismatches.to_excel(writer, sheet_name='Calc Mismatches', index=False)

    # Sheet 8: Data Quality Flags
    flag_summary = df_cleaned['data_quality_flag'].value_counts().reset_index()
    flag_summary.columns = ['Flag', 'Count']
    flag_summary.to_excel(writer, sheet_name='Quality Flags', index=False)

print("Data quality report saved.")

# ============================================================================
# SAVE CLEANING LOG
# ============================================================================
print("\nStep 9: Creating cleaning log...")

log_content = f"""# Data Cleaning Log
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Issues Found

"""

for i, issue in enumerate(issues_log, 1):
    log_content += f"{i}. {issue}\n"

log_content += f"""

## Cleaning Actions Performed

"""

for i, action in enumerate(cleaning_actions, 1):
    log_content += f"{i}. {action}\n"

log_content += f"""

## Business Rules Applied

"""

for i, rule in enumerate(business_rules, 1):
    log_content += f"{i}. {rule}\n"

log_content += f"""

## Summary Statistics

- **Original Records**: {original_shape[0]}
- **Final Records**: {df_cleaned.shape[0]}
- **Records Removed**: {original_shape[0] - df_cleaned.shape[0]}
- **Clean Records**: {(df_cleaned['data_quality_flag'] == 'Clean').sum()}
- **Records with Warnings**: {df_cleaned['data_quality_flag'].str.contains('Warning', na=False).sum()}
- **Invalid Records**: {df_cleaned['data_quality_flag'].str.contains('Invalid', na=False).sum()}

## Assumptions Made

1. Missing discounts are treated as 0% discount when other sales fields are valid
2. "Unknown" is used as a placeholder for missing region and ship_mode
3. Exact duplicate rows are removed automatically
4. Duplicate order IDs with conflicting data are flagged for manual review
5. Dates are parsed using multiple common formats
6. Discount values are assumed to be in decimal format (0.2 = 20%)
7. Maximum allowed discount is 100% (1.0)

## Limitations

1. Some date formats may not be recognized if they use unusual patterns
2. Duplicate order IDs are flagged but not automatically resolved - manual review needed
3. Product name variations (e.g., "Phone" vs "phone") are preserved as data entry differences
4. Sales/profit calculation mismatches are flagged but original values retained for audit
5. Text cleaning is standardized but some legitimate variations may be lost

## Records Removed

- **Exact Duplicates**: {exact_dup_count} rows

## Records Flagged for Review

- **Duplicate Order IDs**: {len(conflicting_duplicates)} records
- **Invalid Shipping Dates**: {invalid_shipping_count} records
- **Negative Discounts**: {negative_discount_count} records
- **High Discounts (>100%)**: {high_discount_count} records
- **Sales Calculation Mismatches**: {sales_mismatch_count} records
- **Profit Calculation Mismatches**: {profit_mismatch_count} records
"""

with open('outputs/cleaning_log.md', 'w', encoding='utf-8') as f:
    f.write(log_content)

print("Cleaning log saved.")

print("\n" + "="*80)
print("DATA CLEANING COMPLETE")
print("="*80)
print(f"Original records: {original_shape[0]}")
print(f"Cleaned records: {df_cleaned.shape[0]}")
print(f"Records removed: {original_shape[0] - df_cleaned.shape[0]}")
print(f"\nFiles created:")
print("  - data/cleaned_orders.xlsx")
print("  - outputs/data_quality_report.xlsx")
print("  - outputs/cleaning_log.md")
