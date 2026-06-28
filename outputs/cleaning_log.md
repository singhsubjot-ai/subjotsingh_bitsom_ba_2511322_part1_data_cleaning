# Data Cleaning Log
Generated: 2026-06-27 16:22:35

## Issues Found

1. Found 22 records where ship_date is before order_date
2. Flagged 24 records with duplicate order_ids for review
3. Filled 25 missing regions with 'Unknown'
4. Filled 21 missing ship_mode with 'Unknown'
5. Filled 26 missing discounts with 0 (where sales valid)
6. Flagged 15 records with negative discount
7. Found 61 records with sales calculation mismatch
8. Found 61 records with profit calculation mismatch


## Cleaning Actions Performed

1. Cleaned customer_name: stripped spaces, standardized case, removed special chars
2. Cleaned segment: stripped spaces, standardized case, removed special chars
3. Cleaned region: stripped spaces, standardized case, removed special chars
4. Cleaned state: stripped spaces, standardized case, removed special chars
5. Cleaned city: stripped spaces, standardized case, removed special chars
6. Cleaned category: stripped spaces, standardized case, removed special chars
7. Cleaned sub_category: stripped spaces, standardized case, removed special chars
8. Cleaned ship_mode: stripped spaces, standardized case, removed special chars
9. Cleaned payment_status: stripped spaces, standardized case, removed special chars
10. Cleaned order_status: stripped spaces, standardized case, removed special chars
11. Parsed and validated dates, calculated shipping_delay_days
12. Removed 20 exact duplicate rows
13. Created calculated columns: calculated_sales, calculated_profit, profit_margin, order_month, order_year


## Business Rules Applied

1. Missing region → Fill as 'Unknown' and flag
2. Missing ship_mode → Fill as 'Unknown' and flag
3. Missing discount → Treat as 0 if sales fields valid
4. Negative discount → Flag as invalid
5. Cancelled orders → Excluded from completed sales summary
6. Failed payments → Excluded from completed sales summary
7. Refunded orders → Separately summarized


## Summary Statistics

- **Original Records**: 932
- **Final Records**: 912
- **Records Removed**: 20
- **Clean Records**: 0
- **Records with Warnings**: 24
- **Invalid Records**: 36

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

- **Exact Duplicates**: 20 rows

## Records Flagged for Review

- **Duplicate Order IDs**: 24 records
- **Invalid Shipping Dates**: 22 records
- **Negative Discounts**: 15 records
- **High Discounts (>100%)**: 0 records
- **Sales Calculation Mismatches**: 61 records
- **Profit Calculation Mismatches**: 61 records
