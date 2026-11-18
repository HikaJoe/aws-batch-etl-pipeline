



import logging
from pathlib import Path
from typing import Dict, Optional, Tuple

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

logger = logging.getLogger(__name__)


def _check_columns(
    dataframe: pd.DataFrame,
    required_columns: list,
    dataset_name: str,
) -> None:
    """Ensure the input DataFrame contains the required columns."""
    missing = set(required_columns) - set(dataframe.columns)

    if missing:
        raise ValueError(
            "{} is missing required columns: {}".format(
                dataset_name, sorted(missing)
            )
        )


def _parse_sale_dates(series: pd.Series) -> pd.Series:
    """Parse the supported ISO and day/month/year date formats."""
    values = series.astype("string").str.strip()

    parsed = pd.to_datetime(
        values,
        format="%Y-%m-%d",
        errors="coerce",
    )

    remaining = parsed.isna() & values.notna()

    parsed.loc[remaining] = pd.to_datetime(
        values.loc[remaining],
        format="%d/%m/%Y",
        errors="coerce",
    )

    return parsed


def _build_rejected(
    original: pd.DataFrame,
    reasons: pd.Series,
) -> pd.DataFrame:
    """Return rejected records with their rejection reasons."""
    rejected = original.loc[reasons.ne("")].copy()
    rejected["rejection_reason"] = reasons.loc[reasons.ne("")]
    return rejected


def clean_customers(
    dataframe: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Clean customer records and quarantine invalid records."""
    required = [
        "customer_id",
        "customer_name",
        "email",
        "city",
        "country",
    ]
    _check_columns(dataframe, required, "customers")

    original = dataframe.copy()
    working = dataframe.drop_duplicates().copy()

    working["customer_id"] = pd.to_numeric(
        working["customer_id"], errors="coerce"
    )
    working["customer_name"] = (
        working["customer_name"].astype("string").str.strip().str.title()
    )

    for column in ["email", "city", "country"]:
        working[column] = (
            working[column].astype("string").str.strip()
        )
        working[column] = working[column].replace("", pd.NA)

    reasons = pd.Series("", index=working.index, dtype="object")

    invalid_id = (
        working["customer_id"].isna()
        | (working["customer_id"] % 1 != 0)
    )
    reasons.loc[invalid_id] += "Invalid or missing customer_id; "

    invalid_name = (
        working["customer_name"].isna()
        | working["customer_name"].eq("")
    )
    reasons.loc[invalid_name] += "Missing customer_name; "

    duplicate_id = working["customer_id"].duplicated(keep="first")
    reasons.loc[duplicate_id] += "Duplicate customer_id; "

    rejected = _build_rejected(working, reasons)
    clean = working.loc[reasons.eq("")].copy()

    clean["customer_id"] = clean["customer_id"].astype("int64")

    logger.info(
        "Customers transformed: %s valid, %s quarantined, %s exact duplicates removed",
        len(clean),
        len(rejected),
        len(original) - len(working),
    )

    return clean.reset_index(drop=True), rejected.reset_index(drop=True)


def clean_products(
    dataframe: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Clean product records and quarantine invalid records."""
    required = [
        "product_id",
        "product_name",
        "category",
        "unit_price",
    ]
    _check_columns(dataframe, required, "products")

    original = dataframe.copy()
    working = dataframe.drop_duplicates().copy()

    working["product_id"] = pd.to_numeric(
        working["product_id"], errors="coerce"
    )
    working["unit_price"] = pd.to_numeric(
        working["unit_price"], errors="coerce"
    )

    for column in ["product_name", "category"]:
        working[column] = (
            working[column].astype("string").str.strip()
        )
        working[column] = working[column].replace("", pd.NA)

    working["product_name"] = working["product_name"].str.title()
    working["category"] = working["category"].str.title()

    reasons = pd.Series("", index=working.index, dtype="object")

    invalid_id = (
        working["product_id"].isna()
        | (working["product_id"] % 1 != 0)
    )
    reasons.loc[invalid_id] += "Invalid or missing product_id; "

    invalid_name = (
        working["product_name"].isna()
        | working["product_name"].eq("")
    )
    reasons.loc[invalid_name] += "Missing product_name; "

    invalid_price = (
        working["unit_price"].isna()
        | (working["unit_price"] <= 0)
    )
    reasons.loc[invalid_price] += "Invalid or non-positive unit_price; "

    duplicate_id = working["product_id"].duplicated(keep="first")
    reasons.loc[duplicate_id] += "Duplicate product_id; "

    rejected = _build_rejected(working, reasons)
    clean = working.loc[reasons.eq("")].copy()

    clean["product_id"] = clean["product_id"].astype("int64")

    logger.info(
        "Products transformed: %s valid, %s quarantined, %s exact duplicates removed",
        len(clean),
        len(rejected),
        len(original) - len(working),
    )

    return clean.reset_index(drop=True), rejected.reset_index(drop=True)


def clean_sales(
    dataframe: pd.DataFrame,
    valid_customer_ids: set,
    valid_product_ids: set,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Clean sales records and quarantine invalid records."""
    required = [
        "sale_id",
        "customer_id",
        "product_id",
        "quantity",
        "total_amount",
        "sale_date",
    ]
    _check_columns(dataframe, required, "sales")

    original = dataframe.copy()
    working = dataframe.drop_duplicates().copy()

    numeric_columns = [
        "sale_id",
        "customer_id",
        "product_id",
        "quantity",
        "total_amount",
    ]

    for column in numeric_columns:
        working[column] = pd.to_numeric(
            working[column], errors="coerce"
        )

    working["sale_date"] = _parse_sale_dates(working["sale_date"])

    reasons = pd.Series("", index=working.index, dtype="object")

    for column in ["sale_id", "customer_id", "product_id"]:
        invalid = (
            working[column].isna()
            | (working[column] % 1 != 0)
        )
        reasons.loc[invalid] += "Invalid or missing {}; ".format(column)

    invalid_quantity = (
        working["quantity"].isna()
        | (working["quantity"] % 1 != 0)
        | (working["quantity"] <= 0)
    )
    reasons.loc[invalid_quantity] += "Invalid quantity; "

    invalid_amount = (
        working["total_amount"].isna()
        | (working["total_amount"] < 0)
    )
    reasons.loc[invalid_amount] += "Invalid total_amount; "

    invalid_date = working["sale_date"].isna()
    reasons.loc[invalid_date] += "Invalid or missing sale_date; "

    invalid_customer = (
        working["customer_id"].notna()
        & ~working["customer_id"].isin(valid_customer_ids)
    )
    reasons.loc[invalid_customer] += "Unknown customer_id; "

    invalid_product = (
        working["product_id"].notna()
        & ~working["product_id"].isin(valid_product_ids)
    )
    reasons.loc[invalid_product] += "Unknown product_id; "

    duplicate_id = working["sale_id"].duplicated(keep="first")
    reasons.loc[duplicate_id] += "Duplicate sale_id; "

    rejected = _build_rejected(working, reasons)
    clean = working.loc[reasons.eq("")].copy()

    for column in ["sale_id", "customer_id", "product_id", "quantity"]:
        clean[column] = clean[column].astype("int64")

    logger.info(
        "Sales transformed: %s valid, %s quarantined, %s exact duplicates removed",
        len(clean),
        len(rejected),
        len(original) - len(working),
    )

    return clean.reset_index(drop=True), rejected.reset_index(drop=True)


def transform_all(
    datasets: Dict[str, pd.DataFrame],
) -> Dict[str, Dict[str, pd.DataFrame]]:
    """Transform all datasets and return clean and rejected records."""
    expected = {"customers", "products", "sales"}

    if set(datasets.keys()) != expected:
        raise ValueError(
            "Expected exactly these datasets: customers, products, sales"
        )

    logger.info("Starting data transformation")

    customers_clean, customers_rejected = clean_customers(
        datasets["customers"]
    )

    products_clean, products_rejected = clean_products(
        datasets["products"]
    )

    sales_clean, sales_rejected = clean_sales(
        datasets["sales"],
        set(customers_clean["customer_id"]),
        set(products_clean["product_id"]),
    )

    result = {
        "cleaned": {
            "customers": customers_clean,
            "products": products_clean,
            "sales": sales_clean,
        },
        "rejected": {
            "customers": customers_rejected,
            "products": products_rejected,
            "sales": sales_rejected,
        },
    }

    logger.info("Data transformation completed")

    return result


def save_processed_data(
    transformed_data: Dict[str, Dict[str, pd.DataFrame]],
    output_dir: Optional[Path] = None,
) -> None:
    """Save clean and quarantined records as CSV files."""
    destination = Path(output_dir) if output_dir else DEFAULT_PROCESSED_DATA_DIR
    rejected_dir = destination / "rejected"

    destination.mkdir(parents=True, exist_ok=True)
    rejected_dir.mkdir(parents=True, exist_ok=True)

    for name, dataframe in transformed_data["cleaned"].items():
        file_path = destination / "{}_clean.csv".format(name)
        dataframe.to_csv(file_path, index=False)
        logger.info("Saved %s records to %s", len(dataframe), file_path)

    for name, dataframe in transformed_data["rejected"].items():
        file_path = rejected_dir / "{}_rejected.csv".format(name)
        dataframe.to_csv(file_path, index=False)
        logger.info("Saved %s rejected records to %s", len(dataframe), file_path)


if __name__ == "__main__":
    from src.extract import extract_all

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    raw_datasets = extract_all()
    transformed = transform_all(raw_datasets)
    save_processed_data(transformed)

    for dataset_name, dataframe in transformed["cleaned"].items():
        rejected_count = len(transformed["rejected"][dataset_name])
        print(
            "{}: {} clean, {} quarantined".format(
                dataset_name, len(dataframe), rejected_count
            )
        )
