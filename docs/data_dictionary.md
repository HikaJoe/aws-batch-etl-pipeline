# Retail Sales Data Dictionary

## 1. Overview

This document describes the structure, meaning, expected data types, and business rules for the synthetic retail sales datasets used in the AWS Batch ETL Pipeline project.

The project contains three raw CSV datasets:

- `customers.csv`
- `products.csv`
- `sales.csv`

The datasets represent a fictional retail business and are generated using Python and Pandas.

The raw datasets intentionally contain controlled data-quality issues to demonstrate data extraction, transformation, validation, and error handling.

## 2. Dataset Summary

| Dataset | Description | Target Records | Generated Records |
|---|---|---:|---:|
| customers.csv | Customer information | 5,000 | 5,025 |
| products.csv | Product catalogue | 500 | 505 |
| sales.csv | Retail transactions | 50,000 | 50,050 |

Generated record counts include intentionally introduced duplicate records.

## 3. Customers Dataset

**File:** `data/raw/customers.csv`

**Description:** Contains customer information for the fictional retail business.

| Column | Data Type | Description | Expected Constraints |
|---|---|---|---|
| customer_id | Integer | Unique customer identifier | Primary key, NOT NULL |
| customer_name | String | Customer's full name | NOT NULL |
| email | String | Customer email address | Nullable |
| city | String | Customer's city | Nullable |
| country | String | Customer's country | NOT NULL |

### Business Rules

- Every customer must have a unique customer ID.
- Customer names must not be empty.
- Email addresses may be missing.
- City values may be missing.
- Country values must be populated.
- Customer names should be consistently formatted.

### Intentional Data Quality Issues

- Missing email addresses.
- Missing city values.
- Inconsistent customer name casing.
- Leading and trailing whitespace in some names.
- Duplicate customer records.

## 4. Products Dataset

**File:** `data/raw/products.csv`

**Description:** Contains product information and pricing for the retail business.

| Column | Data Type | Description | Expected Constraints |
|---|---|---|---|
| product_id | Integer | Unique product identifier | Primary key, NOT NULL |
| product_name | String | Product name | NOT NULL |
| category | String | Product category | Nullable in raw data; required after cleaning |
| unit_price | Decimal | Selling price per unit | Greater than zero |

### Business Rules

- Every product must have a unique product ID.
- Product names must not be empty.
- Product categories should be standardised.
- Unit prices must be numeric and greater than zero.
- Prices should be stored with two decimal places.

### Intentional Data Quality Issues

- Missing product categories.
- Negative product prices.
- Invalid non-numeric price values.
- Inconsistent product name casing.
- Duplicate product records.

## 5. Sales Dataset

**File:** `data/raw/sales.csv`

**Description:** Contains individual retail sales transactions.

Each row represents one product line in a sales transaction.

| Column | Data Type | Description | Expected Constraints |
|---|---|---|---|
| sale_id | Integer | Unique sales record identifier | Primary key, NOT NULL |
| customer_id | Integer | Customer associated with the sale | Foreign key to customers |
| product_id | Integer | Product associated with the sale | Foreign key to products |
| quantity | Integer | Number of units sold | Greater than zero |
| total_amount | Decimal | Total value of the sales record | Greater than zero |
| sale_date | Date | Date the sale occurred | Valid date, NOT NULL |

### Business Rules

- Every sales record must have a unique sale ID.
- Each sales record must reference an existing customer.
- Each sales record must reference an existing product.
- Quantity must be a positive integer.
- Total amount must be numeric and non-negative.
- Sale dates must be valid dates.
- Total amount should equal quantity multiplied by the product unit price.

**Note:** The current synthetic dataset models individual product lines rather than multi-product orders. Therefore, `sale_id` represents a transaction line identifier, and average transaction value is calculated using this model's definition.

### Intentional Data Quality Issues

- Missing quantities.
- Zero and negative quantities.
- Invalid non-numeric quantity values.
- Missing total amounts.
- Negative total amounts.
- Invalid non-numeric monetary values.
- Missing sale dates.
- Mixed date formats.
- Invalid customer foreign-key references.
- Invalid product foreign-key references.
- Duplicate sales records.

## 6. Relationships Between Datasets

The datasets follow a relational structure.

- One customer can have multiple sales records.
- One product can appear in multiple sales records.
- Each sales record references one customer and one product.

### Relationship Diagram

```text
CUSTOMERS
---------
customer_id (PK)
customer_name
email
city
country
     |
     | 1
     |
     | Many
     v
SALES
---------
sale_id (PK)
customer_id (FK)
product_id (FK)
quantity
total_amount
sale_date
     ^
     | Many
     |
     | 1
     |
PRODUCTS
---------
product_id (PK)
product_name
category
unit_price
```

## 7. Data Quality Expectations

The following checks should be performed during transformation and validation.

| Check | Expected Behaviour |
|---|---|
| Duplicate primary keys | Detect and investigate |
| Missing required fields | Flag or quarantine |
| Missing optional fields | Apply documented business rules |
| Invalid numeric values | Detect and reject or quarantine |
| Negative quantities | Reject |
| Invalid product prices | Reject |
| Invalid foreign keys | Reject or quarantine |
| Invalid dates | Reject or quarantine |
| Inconsistent text formatting | Standardise |
| Incorrect sales totals | Flag for investigation |

Invalid records should not be silently discarded. Transformation and validation stages must record how they are handled.

## 8. Data Generation

The datasets are generated using:

- Python
- Pandas
- NumPy
- A fixed random seed for reproducibility

Generator location:

`src/generate_data.py`

To regenerate the datasets from the repository root:

```bash
python src/generate_data.py
```

The generated CSV files are saved under:

`data/raw/`

The raw data directory is excluded from Git to avoid committing generated local datasets.

## 9. Downstream Usage

The datasets will be used by the following pipeline stages:

1. Extraction: Load the raw CSV files.
2. Transformation: Clean, standardise, and prepare the datasets.
3. Validation: Check schemas, business rules, and relationships.
4. Loading: Store valid records in Supabase PostgreSQL.
5. Analytics: Use SQL to analyse sales, products, and customers.

