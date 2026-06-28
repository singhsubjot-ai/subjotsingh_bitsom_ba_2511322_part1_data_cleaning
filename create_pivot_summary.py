import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

print("Creating pivot summary report...")

# Read cleaned data
df = pd.read_excel('data/cleaned_orders.xlsx')

# Filter for valid records (exclude invalid quality flags)
df_valid = df[~df['data_quality_flag'].str.contains('Invalid', na=False)].copy()

# Filter for completed orders only (for main summaries)
df_completed = df_valid[
    (df_valid['order_status'].str.lower().str.contains('completed', na=False)) &
    (df_valid['payment_status'].str.lower().str.contains('paid', na=False))
].copy()

# Create Excel writer
with pd.ExcelWriter('outputs/pivot_summary.xlsx', engine='xlsxwriter') as writer:
    workbook = writer.book

    # Format for currency
    currency_format = workbook.add_format({'num_format': '$#,##0.00'})
    percent_format = workbook.add_format({'num_format': '0.00%'})
    number_format = workbook.add_format({'num_format': '#,##0'})

    # ========================================================================
    # PIVOT 1: Sales and Profit by Region
    # ========================================================================
    print("  Creating Pivot 1: Sales and Profit by Region...")

    pivot1 = df_completed.groupby('region').agg({
        'calculated_sales': 'sum',
        'calculated_profit': 'sum',
        'order_id': 'count'
    }).round(2)

    pivot1.columns = ['Total Sales', 'Total Profit', 'Order Count']
    pivot1['Profit Margin %'] = (pivot1['Total Profit'] / pivot1['Total Sales'] * 100).round(2)
    pivot1 = pivot1.sort_values('Total Sales', ascending=False)
    pivot1.reset_index(inplace=True)

    pivot1.to_excel(writer, sheet_name='Sales by Region', index=False)

    # ========================================================================
    # PIVOT 2: Sales and Profit by Category and Sub-Category
    # ========================================================================
    print("  Creating Pivot 2: Sales by Category and Sub-Category...")

    pivot2 = df_completed.groupby(['category', 'sub_category']).agg({
        'calculated_sales': 'sum',
        'calculated_profit': 'sum',
        'order_id': 'count'
    }).round(2)

    pivot2.columns = ['Total Sales', 'Total Profit', 'Order Count']
    pivot2['Profit Margin %'] = (pivot2['Total Profit'] / pivot2['Total Sales'] * 100).round(2)
    pivot2 = pivot2.sort_values('Total Sales', ascending=False)
    pivot2.reset_index(inplace=True)

    pivot2.to_excel(writer, sheet_name='Sales by Category', index=False)

    # ========================================================================
    # PIVOT 3: Order Count by Ship Mode
    # ========================================================================
    print("  Creating Pivot 3: Order Count by Ship Mode...")

    pivot3 = df_completed.groupby('ship_mode').agg({
        'order_id': 'count',
        'calculated_sales': 'sum',
        'shipping_delay_days': 'mean'
    }).round(2)

    pivot3.columns = ['Order Count', 'Total Sales', 'Avg Shipping Days']
    pivot3 = pivot3.sort_values('Order Count', ascending=False)
    pivot3.reset_index(inplace=True)

    pivot3.to_excel(writer, sheet_name='Orders by Ship Mode', index=False)

    # ========================================================================
    # PIVOT 4: Profit Margin by Customer Segment
    # ========================================================================
    print("  Creating Pivot 4: Profit Margin by Segment...")

    pivot4 = df_completed.groupby('segment').agg({
        'calculated_sales': 'sum',
        'calculated_profit': 'sum',
        'order_id': 'count'
    }).round(2)

    pivot4.columns = ['Total Sales', 'Total Profit', 'Order Count']
    pivot4['Profit Margin %'] = (pivot4['Total Profit'] / pivot4['Total Sales'] * 100).round(2)
    pivot4['Avg Order Value'] = (pivot4['Total Sales'] / pivot4['Order Count']).round(2)
    pivot4 = pivot4.sort_values('Profit Margin %', ascending=False)
    pivot4.reset_index(inplace=True)

    pivot4.to_excel(writer, sheet_name='Profit by Segment', index=False)

    # ========================================================================
    # PIVOT 5: Refunded/Cancelled/Failed Orders by Region
    # ========================================================================
    print("  Creating Pivot 5: Problem Orders by Region...")

    # Filter for problem orders
    df_problems = df_valid[
        df_valid['order_status'].str.lower().str.contains('cancel|refund', na=False) |
        df_valid['payment_status'].str.lower().str.contains('fail', na=False)
    ].copy()

    if len(df_problems) > 0:
        pivot5 = df_problems.groupby(['region', 'order_status']).agg({
            'order_id': 'count',
            'calculated_sales': 'sum'
        }).round(2)

        pivot5.columns = ['Count', 'Total Value']
        pivot5.reset_index(inplace=True)

        pivot5.to_excel(writer, sheet_name='Problem Orders by Region', index=False)
    else:
        # Create empty sheet
        pd.DataFrame({'Message': ['No problem orders found']}).to_excel(
            writer, sheet_name='Problem Orders by Region', index=False
        )

    # ========================================================================
    # PIVOT 6: Monthly Sales Trend
    # ========================================================================
    print("  Creating Pivot 6: Monthly Sales Trend...")

    # Create year-month column
    df_completed['year_month'] = df_completed['order_date'].dt.to_period('M').astype(str)

    pivot6 = df_completed.groupby('year_month').agg({
        'calculated_sales': 'sum',
        'calculated_profit': 'sum',
        'order_id': 'count'
    }).round(2)

    pivot6.columns = ['Total Sales', 'Total Profit', 'Order Count']
    pivot6['Profit Margin %'] = (pivot6['Total Profit'] / pivot6['Total Sales'] * 100).round(2)
    pivot6.reset_index(inplace=True)
    pivot6.columns = ['Year-Month', 'Total Sales', 'Total Profit', 'Order Count', 'Profit Margin %']

    pivot6.to_excel(writer, sheet_name='Monthly Sales Trend', index=False)

    # ========================================================================
    # PIVOT 7: Top 10 Products by Sales
    # ========================================================================
    print("  Creating Pivot 7: Top Products...")

    pivot7 = df_completed.groupby('product_name').agg({
        'calculated_sales': 'sum',
        'calculated_profit': 'sum',
        'order_id': 'count'
    }).round(2)

    pivot7.columns = ['Total Sales', 'Total Profit', 'Order Count']
    pivot7['Profit Margin %'] = (pivot7['Total Profit'] / pivot7['Total Sales'] * 100).round(2)
    pivot7 = pivot7.sort_values('Total Sales', ascending=False).head(10)
    pivot7.reset_index(inplace=True)

    pivot7.to_excel(writer, sheet_name='Top 10 Products', index=False)

    # ========================================================================
    # PIVOT 8: State Performance Summary
    # ========================================================================
    print("  Creating Pivot 8: State Performance...")

    pivot8 = df_completed.groupby('state').agg({
        'calculated_sales': 'sum',
        'calculated_profit': 'sum',
        'order_id': 'count',
        'customer_id': 'nunique'
    }).round(2)

    pivot8.columns = ['Total Sales', 'Total Profit', 'Order Count', 'Unique Customers']
    pivot8['Profit Margin %'] = (pivot8['Total Profit'] / pivot8['Total Sales'] * 100).round(2)
    pivot8['Avg Sales per Customer'] = (pivot8['Total Sales'] / pivot8['Unique Customers']).round(2)
    pivot8 = pivot8.sort_values('Total Sales', ascending=False)
    pivot8.reset_index(inplace=True)

    pivot8.to_excel(writer, sheet_name='State Performance', index=False)

    # ========================================================================
    # SUMMARY SHEET
    # ========================================================================
    print("  Creating Summary Sheet...")

    summary_data = {
        'Metric': [
            'Total Orders (Completed)',
            'Total Sales (Completed)',
            'Total Profit (Completed)',
            'Overall Profit Margin %',
            'Average Order Value',
            'Cancelled Orders',
            'Refunded Orders',
            'Failed Payments',
            'Total Valid Records',
            'Records with Warnings',
            'Invalid Records'
        ],
        'Value': [
            len(df_completed),
            f"${df_completed['calculated_sales'].sum():,.2f}",
            f"${df_completed['calculated_profit'].sum():,.2f}",
            f"{(df_completed['calculated_profit'].sum() / df_completed['calculated_sales'].sum() * 100):.2f}%",
            f"${df_completed['calculated_sales'].mean():,.2f}",
            len(df_valid[df_valid['order_status'].str.lower().str.contains('cancel', na=False)]),
            len(df_valid[df_valid['order_status'].str.lower().str.contains('refund', na=False)]),
            len(df_valid[df_valid['payment_status'].str.lower().str.contains('fail', na=False)]),
            len(df_valid),
            len(df[df['data_quality_flag'].str.contains('Warning', na=False)]),
            len(df[df['data_quality_flag'].str.contains('Invalid', na=False)])
        ]
    }

    summary_df = pd.DataFrame(summary_data)
    summary_df.to_excel(writer, sheet_name='Executive Summary', index=False)

print("\nPivot summary report created successfully!")
print("File: outputs/pivot_summary.xlsx")
print("\nSheets created:")
print("  1. Executive Summary")
print("  2. Sales by Region")
print("  3. Sales by Category")
print("  4. Orders by Ship Mode")
print("  5. Profit by Segment")
print("  6. Problem Orders by Region")
print("  7. Monthly Sales Trend")
print("  8. Top 10 Products")
print("  9. State Performance")
