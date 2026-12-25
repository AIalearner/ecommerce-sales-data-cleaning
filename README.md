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
