


# Data Quality Rules

## 1. Overview

This document defines the data quality and transformation rules applied to the retail sales datasets.

The pipeline processes three datasets:

- Customers
- Products
- Sales

Raw data is preserved unchanged. Valid records are written to cleaned datasets, while invalid records are quarantined with rejection reasons.

## 2. General Rules

- Remove exact duplicate rows.
- Preserve original raw CSV files.
- Trim leading and trailing whitespace.
- Standardise text values using title case.
- Convert numeric fields into appropriate numeric types.
- Convert supported date formats into datetime values.
- Quarantine invalid records rather than silently deleting them.
- Preserve optional missing values where permitted by the database schema.

## 3. Customer Data Rules

| Field | Rule |
|---|---|
| customer_id | Required, unique, integer |
| customer_name | Required, non-empty |
| email | Optional |
| city | Optional |
| country | Optional |

Invalid records are quarantined when:

- Customer ID is missing or invalid.
- Customer name is missing.
- Customer ID is duplicated.

## 4. Product Data Rules

| Field | Rule |
|---|---|
| product_id | Required, unique, integer |
| product_name | Required, non-empty |
| category | Optional |
| unit_price | Required, numeric and greater than zero |

Invalid records are quarantined when:

- Product ID is missing or invalid.
- Product name is missing.
- Unit price is missing, non-numeric or non-positive.
- Product ID is duplicated.

## 5. Sales Data Rules

| Field | Rule |
|---|---|
| sale_id | Required, unique, integer |
| customer_id | Must reference a valid customer |
| product_id | Must reference a valid product |
| quantity | Required, positive integer |
| total_amount | Required, numeric and non-negative |
| sale_date | Required, valid date |

Supported date formats:

- YYYY-MM-DD
- DD/MM/YYYY

Invalid sales records are quarantined when:

- Required identifiers are missing or invalid.
- Quantity is missing, non-numeric, non-integer or non-positive.
- Total amount is missing, non-numeric or negative.
- Sale date is missing or invalid.
- Customer or product references do not exist in the cleaned datasets.
- Sale ID is duplicated.

## 6. Quarantine Strategy

Invalid records are retained separately for investigation.

Each quarantined record includes a `rejection_reason` column describing the reason or reasons it was rejected.

Output location:

`data/processed/rejected/`

Files:

- customers_rejected.csv
- products_rejected.csv
- sales_rejected.csv

## 7. Transformation Outputs

Cleaned datasets:

- customers_clean.csv
- products_clean.csv
- sales_clean.csv

Location:

`data/processed/`

## 8. Current Transformation Results

| Dataset | Raw | Exact duplicates removed | Clean | Quarantined |
|---|---:|---:|---:|---:|
| Customers | 5,025 | 25 | 5,000 | 0 |
| Products | 505 | 5 | 490 | 10 |
| Sales | 50,050 | 50 | 48,632 | 1,368 |
| Total | 55,580 | 80 | 54,122 | 1,378 |

## 9. Data Integrity

- Cleaned customer IDs are unique.
- Cleaned product IDs are unique.
- Cleaned sale IDs are unique.
- Every cleaned sale references a valid cleaned customer.
- Every cleaned sale references a valid cleaned product.
- Invalid records are kept out of the cleaned datasets.

## 10. Important Limitations

The current transformation checks whether sales reference valid customers and products.

It does not yet verify whether `total_amount` equals `quantity × unit_price`. That business-rule check should be considered during the validation stage, taking account of the fact that some source product prices were deliberately corrupted.
