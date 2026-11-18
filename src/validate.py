


import logging
from typing import Dict, List, Optional

import pandas as pd

logger = logging.getLogger(__name__)


REQUIRED_COLUMNS = {
    "customers": [
        "customer_id",
        "customer_name",
        "email",
        "city",
        "country",
    ],
    "products": [
        "product_id",
        "product_name",
        "category",
        "unit_price",
    ],
    "sales": [
        "sale_id",
        "customer_id",
        "product_id",
        "quantity",
        "total_amount",
        "sale_date",
    ],
}


class DataValidationError(Exception):
    """Raised when one or more datasets fail validation."""


def _add_check(
    checks: List[dict],
    name: str,
    passed: bool,
    message: str,
    affected_records: int = 0,
) -> None:
    checks.append({
        "check": name,
        "passed": bool(passed),
        "message": message,
        "affected_records": int(affected_records),
    })


def validate_schema(
    dataframe: pd.DataFrame,
    dataset_name: str,
    checks: List[dict],
) -> bool:
    """Check whether a dataset contains all required columns."""
    required = REQUIRED_COLUMNS[dataset_name]
    missing = set(required) - set(dataframe.columns)

    _add_check(
        checks,
        "{}_schema".format(dataset_name),
        not missing,
        "Missing columns: {}".format(sorted(missing)) if missing
        else "All required columns are present",
        len(missing),
    )

    return not missing


def validate_primary_key(
    dataframe: pd.DataFrame,
    column: str,
    dataset_name: str,
    checks: List[dict],
) -> None:
    """Check primary key values for nulls, duplicates and integer values."""
    values = pd.to_numeric(dataframe[column], errors="coerce")

    invalid = (
        values.isna()
        | (values % 1 != 0)
    )

    duplicates = values.duplicated(keep=False) & values.notna()

    affected = int((invalid | duplicates).sum())

    _add_check(
        checks,
        "{}_{}_primary_key".format(dataset_name, column),
        affected == 0,
        "Primary key is valid" if affected == 0
        else "Invalid or duplicate primary key values found",
        affected,
    )


def validate_required_fields(
    dataframe: pd.DataFrame,
    columns: List[str],
    dataset_name: str,
    checks: List[dict],
) -> None:
    """Check mandatory fields for null or blank values."""
    invalid_rows = pd.Series(False, index=dataframe.index)

    for column in columns:
        missing = dataframe[column].isna()

        if pd.api.types.is_string_dtype(dataframe[column]):
            missing = missing | dataframe[column].str.strip().eq("")

        invalid_rows = invalid_rows | missing

    affected = int(invalid_rows.sum())

    _add_check(
        checks,
        "{}_required_fields".format(dataset_name),
        affected == 0,
        "Required fields are populated" if affected == 0
        else "Missing required values found",
        affected,
    )


def validate_products(
    dataframe: pd.DataFrame,
    checks: List[dict],
) -> None:
    """Validate product-specific business rules."""
    prices = pd.to_numeric(dataframe["unit_price"], errors="coerce")
    invalid = prices.isna() | (prices <= 0)

    _add_check(
        checks,
        "products_unit_price",
        not invalid.any(),
        "All product prices are positive" if not invalid.any()
        else "Invalid or non-positive product prices found",
        int(invalid.sum()),
    )


def validate_sales(
    dataframe: pd.DataFrame,
    customer_ids: set,
    product_ids: set,
    checks: List[dict],
) -> None:
    """Validate sales business rules and foreign-key relationships."""
    quantity = pd.to_numeric(dataframe["quantity"], errors="coerce")
    amount = pd.to_numeric(dataframe["total_amount"], errors="coerce")

    invalid_quantity = (
        quantity.isna()
        | (quantity % 1 != 0)
        | (quantity <= 0)
    )

    _add_check(
        checks,
        "sales_quantity",
        not invalid_quantity.any(),
        "All quantities are positive integers" if not invalid_quantity.any()
        else "Invalid quantities found",
        int(invalid_quantity.sum()),
    )

    invalid_amount = amount.isna() | (amount < 0)

    _add_check(
        checks,
        "sales_total_amount",
        not invalid_amount.any(),
        "All amounts are non-negative" if not invalid_amount.any()
        else "Invalid total amounts found",
        int(invalid_amount.sum()),
    )

    dates = pd.to_datetime(dataframe["sale_date"], errors="coerce")
    invalid_dates = dates.isna()

    _add_check(
        checks,
        "sales_sale_date",
        not invalid_dates.any(),
        "All sale dates are valid" if not invalid_dates.any()
        else "Invalid sale dates found",
        int(invalid_dates.sum()),
    )

    customers = pd.to_numeric(dataframe["customer_id"], errors="coerce")
    invalid_customers = (
        customers.isna() | ~customers.isin(customer_ids)
    )

    _add_check(
        checks,
        "sales_customer_foreign_key",
        not invalid_customers.any(),
        "All customer references exist" if not invalid_customers.any()
        else "Unknown customer references found",
        int(invalid_customers.sum()),
    )

    products = pd.to_numeric(dataframe["product_id"], errors="coerce")
    invalid_products = (
        products.isna() | ~products.isin(product_ids)
    )

    _add_check(
        checks,
        "sales_product_foreign_key",
        not invalid_products.any(),
        "All product references exist" if not invalid_products.any()
        else "Unknown product references found",
        int(invalid_products.sum()),
    )


def validate_all(
    datasets: Dict[str, pd.DataFrame],
    raise_on_error: bool = False,
) -> dict:
    """
    Validate cleaned datasets.

    Returns a validation report. When raise_on_error is True,
    raises DataValidationError if any check fails.
    """
    expected = set(REQUIRED_COLUMNS)

    if set(datasets) != expected:
        raise ValueError(
            "Expected exactly these datasets: {}".format(
                sorted(expected)
            )
        )

    checks = []

    logger.info("Starting data validation")

    # Schema checks first. Avoid accessing missing columns.
    schema_results = {}

    for name, dataframe in datasets.items():
        schema_results[name] = validate_schema(
            dataframe, name, checks
        )

    if not all(schema_results.values()):
        report = _build_report(checks)

        if raise_on_error:
            raise DataValidationError(
                "Validation failed because one or more schemas are invalid"
            )

        return report

    validate_primary_key(
        datasets["customers"], "customer_id", "customers", checks
    )
    validate_required_fields(
        datasets["customers"],
        ["customer_id", "customer_name"],
        "customers",
        checks,
    )

    validate_primary_key(
        datasets["products"], "product_id", "products", checks
    )
    validate_required_fields(
        datasets["products"],
        ["product_id", "product_name", "unit_price"],
        "products",
        checks,
    )
    validate_products(datasets["products"], checks)

    validate_primary_key(
        datasets["sales"], "sale_id", "sales", checks
    )
    validate_required_fields(
        datasets["sales"],
        [
            "sale_id",
            "customer_id",
            "product_id",
            "quantity",
            "total_amount",
            "sale_date",
        ],
        "sales",
        checks,
    )

    customer_ids = set(datasets["customers"]["customer_id"].dropna())
    product_ids = set(datasets["products"]["product_id"].dropna())

    validate_sales(
        datasets["sales"],
        customer_ids,
        product_ids,
        checks,
    )

    report = _build_report(checks)

    logger.info(
        "Validation completed: %s passed, %s failed",
        report["passed_checks"],
        report["failed_checks"],
    )

    if raise_on_error and not report["passed"]:
        raise DataValidationError(
            "Data validation failed. Database loading must be stopped."
        )

    return report


def _build_report(checks: List[dict]) -> dict:
    """Build a summary report from individual checks."""
    passed = sum(check["passed"] for check in checks)
    failed = len(checks) - passed

    return {
        "passed": failed == 0,
        "total_checks": len(checks),
        "passed_checks": passed,
        "failed_checks": failed,
        "checks": checks,
    }


def print_validation_report(report: dict) -> None:
    """Print a readable validation summary."""
    print("\nDATA VALIDATION REPORT")
    print("=" * 60)

    for check in report["checks"]:
        status = "PASS" if check["passed"] else "FAIL"

        print(
            "[{}] {} - {}".format(
                status,
                check["check"],
                check["message"],
            )
        )

    print("=" * 60)
    print("Total checks: {}".format(report["total_checks"]))
    print("Passed: {}".format(report["passed_checks"]))
    print("Failed: {}".format(report["failed_checks"]))
    print("Overall result: {}".format(
        "PASSED" if report["passed"] else "FAILED"
    ))


if __name__ == "__main__":
    from src.extract import extract_all
    from src.transform import transform_all

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    raw_datasets = extract_all()
    transformed = transform_all(raw_datasets)

    report = validate_all(
        transformed["cleaned"],
        raise_on_error=False,
    )

    print_validation_report(report)

    if not report["passed"]:
        raise SystemExit("Validation failed. Do not load data.")
