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

## Project Structure

```text
ecommerce-sales-data-cleaning/
├── docs/                       # Processing logs and documentation images
├── reports/                    # Generated sales reports and visualizations
├── clean_01_price.py           # Price validation and recovery
├── clean_02_quantity.py        # Deduplication and quantity correction
├── clean_03_date.py            # Date validation and recovery
├── clean_04_category.py        # Categorical data standardization
├── generate_report.py          # Automated report generation
├── main.py                     # Pipeline entry point
├── raw_sales_export.csv        # Original dataset
├── cleaned_sales_final.csv     # Final cleaned dataset
├── requirements.txt            # Python dependencies
├── .gitignore
└── README.md
```

The pipeline is divided into independent processing modules
to improve maintainability, readability, and debugging efficiency.

## How to Run

### Requirements

- Python 3.12 (tested environment)
- Pandas
- Matplotlib

### Install Dependencies

Download or clone this repository and open a terminal
in the project root directory.

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

### Full Pipeline Mode

```bash
python main.py
```

This mode executes the entire cleaning and reporting pipeline
automatically, without generating intermediate CSV files.

The program generates:

- Final cleaned CSV dataset
- Monthly sales summary
- Monthly sales visualization
- Country-level sales visualizations for each available month

### Independent Debugging Mode

Each module can also be executed independently in sequence:

```bash
python clean_01_price.py
python clean_02_quantity.py
python clean_03_date.py
python clean_04_category.py
python generate_report.py
```

Intermediate CSV files are generated during standalone execution,
allowing developers to inspect processing results and identify
issues at each stage.

## Limitations

- This project uses synthetic e-commerce data to simulate
  a real-world data cleaning and reporting scenario.
- Data cleaning rules are tailored to the provided dataset
  and its specific business requirements.
- Automatic corrections are performed only when supported
  by the defined validation rules.
- Manual corrections simulate client-confirmed information
  and must be independently verified for real-world datasets.
- The current reporting period validation is configured
  for October and November 2026.
- Sales calculations are designed for USD-denominated records.
  Multi-currency conversion is not implemented.
- Different datasets may require adjustments to validation
  rules, column definitions, and business logic.

The project prioritizes simplicity, transparency, and reliable
data processing over unnecessary generalization.
