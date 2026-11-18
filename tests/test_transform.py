




import pandas as pd

from src.transform import (
    clean_customers,
    clean_products,
    clean_sales,
    transform_all,
    save_processed_data,
)


def test_clean_customers():
    data = pd.DataFrame([
        [1, "  JOHN DOE ", None, None, "Kenya"],
        [2, "Jane Smith", "jane@example.com", "Nairobi", "Kenya"],
        [2, "Jane Smith", "jane@example.com", "Nairobi", "Kenya"],
    ], columns=[
        "customer_id", "customer_name", "email", "city", "country"
    ])

    clean, rejected = clean_customers(data)

    assert len(clean) == 2
    assert len(rejected) == 0
    assert clean.loc[0, "customer_name"] == "John Doe"
    assert pd.isna(clean.loc[0, "email"])


def test_clean_customers_quarantines_invalid_records():
    data = pd.DataFrame([
        [None, "John Doe", None, None, "Kenya"],
        [2, None, None, None, "Kenya"],
    ], columns=[
        "customer_id", "customer_name", "email", "city", "country"
    ])

    clean, rejected = clean_customers(data)

    assert len(clean) == 0
    assert len(rejected) == 2
    assert rejected["rejection_reason"].notna().all()


def test_clean_products():
    data = pd.DataFrame([
        [1, "  LAPTOP ", "electronics", 1200.00],
        [2, "Phone", None, 500.00],
        [3, "Invalid Product", "electronics", -10.00],
    ], columns=[
        "product_id", "product_name", "category", "unit_price"
    ])

    clean, rejected = clean_products(data)

    assert len(clean) == 2
    assert len(rejected) == 1
    assert clean.loc[0, "product_name"] == "Laptop"
    assert clean.loc[0, "category"] == "Electronics"
    assert pd.isna(clean.loc[1, "category"])


def test_clean_sales():
    data = pd.DataFrame([
        [1, 1, 10, 2, 100.00, "2023-01-15"],
        [2, 1, 10, 0, 0.00, "2023-01-16"],
        [3, 99, 10, 1, 50.00, "2023-01-17"],
        [4, 1, 10, 2, 100.00, "15/01/2023"],
    ], columns=[
        "sale_id", "customer_id", "product_id",
        "quantity", "total_amount", "sale_date"
    ])

    clean, rejected = clean_sales(
        data,
        valid_customer_ids={1},
        valid_product_ids={10},
    )

    assert len(clean) == 2
    assert len(rejected) == 2
    assert clean["sale_date"].notna().all()
    assert clean["quantity"].gt(0).all()


def test_transform_all():
    datasets = {
        "customers": pd.DataFrame([
            [1, "John Doe", None, None, "Kenya"]
        ], columns=[
            "customer_id", "customer_name", "email", "city", "country"
        ]),
        "products": pd.DataFrame([
            [10, "Laptop", "Electronics", 100.00]
        ], columns=[
            "product_id", "product_name", "category", "unit_price"
        ]),
        "sales": pd.DataFrame([
            [100, 1, 10, 2, 200.00, "2023-01-15"]
        ], columns=[
            "sale_id", "customer_id", "product_id",
            "quantity", "total_amount", "sale_date"
        ]),
    }

    result = transform_all(datasets)

    assert len(result["cleaned"]["customers"]) == 1
    assert len(result["cleaned"]["products"]) == 1
    assert len(result["cleaned"]["sales"]) == 1


def test_transform_all_rejects_invalid_foreign_keys():
    datasets = {
        "customers": pd.DataFrame([
            [1, "John Doe", None, None, "Kenya"]
        ], columns=[
            "customer_id", "customer_name", "email", "city", "country"
        ]),
        "products": pd.DataFrame([
            [10, "Laptop", "Electronics", 100.00]
        ], columns=[
            "product_id", "product_name", "category", "unit_price"
        ]),
        "sales": pd.DataFrame([
            [100, 999, 10, 2, 200.00, "2023-01-15"]
        ], columns=[
            "sale_id", "customer_id", "product_id",
            "quantity", "total_amount", "sale_date"
        ]),
    }

    result = transform_all(datasets)

    assert len(result["cleaned"]["sales"]) == 0
    assert len(result["rejected"]["sales"]) == 1
    assert "Unknown customer_id" in (
        result["rejected"]["sales"].iloc[0]["rejection_reason"]
    )


def test_save_processed_data(tmp_path):
    transformed = {
        "cleaned": {
            "customers": pd.DataFrame({"customer_id": [1]}),
            "products": pd.DataFrame({"product_id": [10]}),
            "sales": pd.DataFrame({"sale_id": [100]}),
        },
        "rejected": {
            "customers": pd.DataFrame(),
            "products": pd.DataFrame(),
            "sales": pd.DataFrame(),
        },
    }

    save_processed_data(transformed, tmp_path)

    assert (tmp_path / "customers_clean.csv").exists()
    assert (tmp_path / "products_clean.csv").exists()
    assert (tmp_path / "sales_clean.csv").exists()
    assert (tmp_path / "rejected" / "sales_rejected.csv").exists()
