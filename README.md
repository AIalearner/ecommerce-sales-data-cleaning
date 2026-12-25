# ecommerce-sales-data-cleaning
Python pipeline for cleaning synthetic e-commerce sales data, validating order records, and generating automated monthly sales reports.

## Project Overview

This project implements a Python-based data cleaning and reporting pipeline for e-commerce sales records, transforming inconsistent raw CSV data into standardized datasets and automated visual reports.

The core design philosophy is to keep data processing simple, transparent, and tailored to the specific dataset and business requirements, avoiding unnecessary complexity and unsupported assumptions.

Automatic corrections are performed only when sufficient evidence is available. Unresolved or ambiguous records are explicitly identified and reported for manual review rather than silently modified.

## Key Data Cleaning Strategies

### Conditional Price Recovery
Missing unit prices are recovered only when the same product SKU has a unique valid reference price in the dataset. Ambiguous cases are flagged for manual review instead of being automatically estimated.

### Composite Key-Based Deduplication
A composite key consisting of `order_id` and `line_id` is used to identify duplicate records. Identical records are removed, incomplete duplicates are evaluated against available information, and conflicting records are reported for manual resolution.

### Order-Level Date Recovery
Missing or invalid dates are recovered using valid and consistent dates from other line items belonging to the same order, avoiding arbitrary date assumptions.

### Controlled Manual Review
When available information is insufficient to justify an automatic correction, the affected records are explicitly reported for manual review. Manual corrections in this demonstration simulate information confirmed by a client.

### Modular and Dual-Mode Execution
Each processing module can be executed independently for debugging and intermediate data inspection. Alternatively, the entire pipeline can be executed through a single entry point to generate the final cleaned dataset and sales reports.

## Results

### Data Quality Improvement

The cleaning pipeline reduced the original 258 order line
records to 252 records by removing duplicates and resolving
conflicting records.

Missing prices, missing quantities, zero quantities, and
missing dates were resolved. Inconsistent categorical values
were standardized, and unnecessary customer information
was removed to minimize privacy risks.

![Data Quality Improvement](docs/cleaned_summary.png)

### Transparent Processing and Exception Handling

The pipeline provides clear processing logs that distinguish
initial data conditions, applied corrections, and records
requiring manual review.

- `[START]`: Initial data quality conditions.
- `[CHANGE]`: Applied corrections and modifications.
- `[REVIEW]`: Abnormal or conflicting records requiring review.

#### Deduplication and Quantity Repair

![Deduplication and Quantity Repair](docs/logs_1.png)

#### Date Recovery and Validation

![Date Recovery and Validation](docs/logs_2.png)

Manual confirmations shown in these logs represent simulated
client responses for demonstration purposes.

### Automated Sales Reports

The reporting module automatically identifies available
months in the cleaned dataset and generates monthly sales
summaries and country-level sales visualizations.

#### Monthly Sales Overview

![Monthly Sales](reports/monthly_sales.png)

#### Sales by Country — October 2026

![October Sales by Country](reports/sales_by_country_2026-10.png)

#### Sales by Country — November 2026

![November Sales by Country](reports/sales_by_country_2026-11.png)

### Input and Output Files

- [Original Sales Dataset](raw_sales_export.csv)
- [Cleaned Sales Dataset](cleaned_sales_final.csv)
- [Monthly Sales Summary](reports/monthly_sales_summary.csv)
