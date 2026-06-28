import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import warnings
warnings.filterwarnings('ignore')

print("Creating screenshots...")

# Set up matplotlib style
plt.style.use('default')
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'

# ============================================================================
# SCREENSHOT 1: Raw Data Preview
# ============================================================================
print("  Creating screenshot 1: Raw data preview...")

df_raw = pd.read_excel('data/raw_orders.xlsx')

fig, ax = plt.subplots(figsize=(16, 10))
ax.axis('tight')
ax.axis('off')

# Take first 15 rows and key columns for readability
display_cols = ['order_id', 'order_date', 'ship_date', 'customer_name', 'region',
                'category', 'ship_mode', 'quantity', 'discount', 'sales', 'order_status']
df_display = df_raw[display_cols].head(15)

# Create table
table = ax.table(cellText=df_display.values,
                colLabels=df_display.columns,
                cellLoc='left',
                loc='center',
                bbox=[0, 0, 1, 1])

table.auto_set_font_size(False)
table.set_fontsize(8)
table.scale(1, 2)

# Style header
for i in range(len(display_cols)):
    table[(0, i)].set_facecolor('#4472C4')
    table[(0, i)].set_text_props(weight='bold', color='white')

# Style rows
for i in range(1, len(df_display) + 1):
    for j in range(len(display_cols)):
        if i % 2 == 0:
            table[(i, j)].set_facecolor('#E7E6E6')
        else:
            table[(i, j)].set_facecolor('white')

plt.title('Raw Data Preview - First 15 Rows\n(Before Cleaning)',
          fontsize=14, fontweight='bold', pad=20)

plt.savefig('screenshots/raw_data_preview.png', dpi=150, bbox_inches='tight')
plt.close()
print("    Saved: raw_data_preview.png")

# ============================================================================
# SCREENSHOT 2: Cleaned Data Preview
# ============================================================================
print("  Creating screenshot 2: Cleaned data preview...")

df_cleaned = pd.read_excel('data/cleaned_orders.xlsx')

fig, ax = plt.subplots(figsize=(16, 10))
ax.axis('tight')
ax.axis('off')

# Take first 15 rows and key columns including calculated ones
display_cols = ['order_id', 'order_date', 'customer_name', 'region',
                'cleaned_discount', 'calculated_sales', 'calculated_profit',
                'profit_margin', 'shipping_delay_days', 'data_quality_flag']
df_display = df_cleaned[display_cols].head(15).copy()

# Format numeric columns for display
df_display['calculated_sales'] = df_display['calculated_sales'].apply(lambda x: f"${x:.2f}")
df_display['calculated_profit'] = df_display['calculated_profit'].apply(lambda x: f"${x:.2f}")
df_display['profit_margin'] = df_display['profit_margin'].apply(lambda x: f"{x*100:.1f}%")
df_display['cleaned_discount'] = df_display['cleaned_discount'].apply(lambda x: f"{x*100:.0f}%")

# Create table
table = ax.table(cellText=df_display.values,
                colLabels=df_display.columns,
                cellLoc='left',
                loc='center',
                bbox=[0, 0, 1, 1])

table.auto_set_font_size(False)
table.set_fontsize(7)
table.scale(1, 2)

# Style header
for i in range(len(display_cols)):
    table[(0, i)].set_facecolor('#70AD47')
    table[(0, i)].set_text_props(weight='bold', color='white')

# Style rows
for i in range(1, len(df_display) + 1):
    for j in range(len(display_cols)):
        if i % 2 == 0:
            table[(i, j)].set_facecolor('#E7E6E6')
        else:
            table[(i, j)].set_facecolor('white')

plt.title('Cleaned Data Preview - First 15 Rows\n(After Cleaning with Calculated Columns)',
          fontsize=14, fontweight='bold', pad=20)

plt.savefig('screenshots/cleaned_data_preview.png', dpi=150, bbox_inches='tight')
plt.close()
print("    Saved: cleaned_data_preview.png")

# ============================================================================
# SCREENSHOT 3: Pivot Summary 1 - Sales by Region
# ============================================================================
print("  Creating screenshot 3: Sales by Region pivot...")

pivot_data = pd.read_excel('outputs/pivot_summary.xlsx', sheet_name='Sales by Region')

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

# Left: Table
ax1.axis('tight')
ax1.axis('off')

table = ax1.table(cellText=pivot_data.values,
                 colLabels=pivot_data.columns,
                 cellLoc='left',
                 loc='center',
                 bbox=[0, 0, 1, 1])

table.auto_set_font_size(False)
table.set_fontsize(9)
table.scale(1, 2.5)

# Style header
for i in range(len(pivot_data.columns)):
    table[(0, i)].set_facecolor('#4472C4')
    table[(0, i)].set_text_props(weight='bold', color='white')

# Style rows
for i in range(1, len(pivot_data) + 1):
    for j in range(len(pivot_data.columns)):
        if i % 2 == 0:
            table[(i, j)].set_facecolor('#E7E6E6')

ax1.set_title('Sales and Profit by Region (Table)', fontweight='bold', fontsize=12)

# Right: Bar chart
regions = pivot_data['region']
sales = pivot_data['Total Sales']
profit = pivot_data['Total Profit']

x = range(len(regions))
width = 0.35

bars1 = ax2.bar([i - width/2 for i in x], sales, width, label='Total Sales', color='#4472C4')
bars2 = ax2.bar([i + width/2 for i in x], profit, width, label='Total Profit', color='#70AD47')

ax2.set_xlabel('Region', fontweight='bold')
ax2.set_ylabel('Amount ($)', fontweight='bold')
ax2.set_title('Sales and Profit by Region (Chart)', fontweight='bold', fontsize=12)
ax2.set_xticks(x)
ax2.set_xticklabels(regions, rotation=45, ha='right')
ax2.legend()
ax2.grid(axis='y', alpha=0.3)

# Format y-axis as currency
ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))

plt.tight_layout()
plt.savefig('screenshots/pivot_summary_1.png', dpi=150, bbox_inches='tight')
plt.close()
print("    Saved: pivot_summary_1.png")

# ============================================================================
# SCREENSHOT 4: Pivot Summary 2 - Monthly Sales Trend
# ============================================================================
print("  Creating screenshot 4: Monthly Sales Trend...")

pivot_data = pd.read_excel('outputs/pivot_summary.xlsx', sheet_name='Monthly Sales Trend')

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 10))

# Top: Table
ax1.axis('tight')
ax1.axis('off')

table = ax1.table(cellText=pivot_data.values,
                 colLabels=pivot_data.columns,
                 cellLoc='center',
                 loc='center',
                 bbox=[0, 0, 1, 1])

table.auto_set_font_size(False)
table.set_fontsize(9)
table.scale(1, 2)

# Style header
for i in range(len(pivot_data.columns)):
    table[(0, i)].set_facecolor('#C65911')
    table[(0, i)].set_text_props(weight='bold', color='white')

# Style rows
for i in range(1, len(pivot_data) + 1):
    for j in range(len(pivot_data.columns)):
        if i % 2 == 0:
            table[(i, j)].set_facecolor('#E7E6E6')

ax1.set_title('Monthly Sales Trend (Table)', fontweight='bold', fontsize=12, pad=10)

# Bottom: Line chart
months = pivot_data['Year-Month']
sales = pivot_data['Total Sales']
profit = pivot_data['Total Profit']

ax2.plot(months, sales, marker='o', linewidth=2, markersize=8,
         label='Total Sales', color='#4472C4')
ax2.plot(months, profit, marker='s', linewidth=2, markersize=8,
         label='Total Profit', color='#70AD47')

ax2.set_xlabel('Month', fontweight='bold')
ax2.set_ylabel('Amount ($)', fontweight='bold')
ax2.set_title('Monthly Sales and Profit Trend (Chart)', fontweight='bold', fontsize=12)
ax2.legend()
ax2.grid(True, alpha=0.3)
ax2.tick_params(axis='x', rotation=45)

# Format y-axis as currency
ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))

plt.tight_layout()
plt.savefig('screenshots/pivot_summary_2.png', dpi=150, bbox_inches='tight')
plt.close()
print("    Saved: pivot_summary_2.png")

print("\nAll screenshots created successfully!")
print("Screenshots saved in: screenshots/")
