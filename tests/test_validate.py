


import pandas as pd
import pytest

from src.validate import (
    DataValidationError,
    validate_all,
)


@pytest.fixture
def valid_datasets():
    return {
        "customers": pd.DataFrame([
            [1, "John Doe", None, "Nairobi", "Kenya"],
            [2, "Jane Smith", "jane@example.com", "Mombasa", "Kenya"],
        ], columns=[
            "customer_id", "customer_name", "email", "city", "country"
        ]),
        "products": pd.DataFrame([
            [10, "Laptop", "Electronics", 1000.00],
            [20, "Phone", "Electronics", 500.00],
        ], columns=[
            "product_id", "product_name", "category", "unit_price"
        ]),
        "sales": pd.DataFrame([
            [100, 1, 10, 2, 2000.00, "2023-01-15"],
            [101, 2, 20, 1, 500.00, "2023-01-16"],
        ], columns=[
            "sale_id", "customer_id", "product_id",
            "quantity", "total_amount", "sale_date"
        ]),
    }


def test_valid_datasets_pass(valid_datasets):
    report = validate_all(valid_datasets)

    assert report["passed"] is True
    assert report["failed_checks"] == 0
    assert report["passed_checks"] == 15


def test_duplicate_customer_ids_fail(valid_datasets):
    valid_datasets["customers"].loc[1, "customer_id"] = 1

    report = validate_all(valid_datasets)

    assert report["passed"] is False
    assert any(
        check["check"] == "customers_customer_id_primary_key"
        and not check["passed"]
        for check in report["checks"]
    )


def test_invalid_product_price_fails(valid_datasets):
    valid_datasets["products"].loc[0, "unit_price"] = -100

    report = validate_all(valid_datasets)

    assert report["passed"] is False
    assert any(
        check["check"] == "products_unit_price"
        and not check["passed"]
        for check in report["checks"]
    )


def test_invalid_sales_quantity_fails(valid_datasets):
    valid_datasets["sales"].loc[0, "quantity"] = 0

    report = validate_all(valid_datasets)

    assert report["passed"] is False
    assert any(
        check["check"] == "sales_quantity"
        and not check["passed"]
        for check in report["checks"]
    )


def test_invalid_customer_reference_fails(valid_datasets):
    valid_datasets["sales"].loc[0, "customer_id"] = 999

    report = validate_all(valid_datasets)

    assert report["passed"] is False
    assert any(
        check["check"] == "sales_customer_foreign_key"
        and not check["passed"]
        for check in report["checks"]
    )


def test_missing_column_fails(valid_datasets):
    valid_datasets["customers"] = (
        valid_datasets["customers"].drop(columns=["customer_name"])
    )

    report = validate_all(valid_datasets)

    assert report["passed"] is False
    assert report["failed_checks"] == 1


def test_raise_on_validation_failure(valid_datasets):
    valid_datasets["products"].loc[0, "unit_price"] = -10

    with pytest.raises(DataValidationError):
        validate_all(valid_datasets, raise_on_error=True)


def test_invalid_dataset_names_raise_error(valid_datasets):
    del valid_datasets["sales"]

    with pytest.raises(ValueError):
        validate_all(valid_datasets)
