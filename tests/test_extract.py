


import pandas as pd
import pytest

from src.extract import (
    extract_csv,
    extract_customers,
    extract_products,
    extract_sales,
    extract_all,
)


def test_extract_csv_success(tmp_path):
    """Extract a valid CSV file into a DataFrame."""
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text("id,name\n1,Alice\n2,Bob\n")

    result = extract_csv("sample.csv", tmp_path)

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert list(result.columns) == ["id", "name"]


def test_extract_csv_file_not_found(tmp_path):
    """Raise an error when the requested file does not exist."""
    with pytest.raises(FileNotFoundError):
        extract_csv("missing.csv", tmp_path)


def test_extract_csv_empty_file(tmp_path):
    """Reject a zero-byte CSV file."""
    (tmp_path / "empty.csv").write_text("")

    with pytest.raises(ValueError, match="empty"):
        extract_csv("empty.csv", tmp_path)


def test_extract_csv_header_only(tmp_path):
    """Reject a CSV containing headers but no records."""
    (tmp_path / "empty.csv").write_text("id,name\n")

    with pytest.raises(ValueError, match="no records"):
        extract_csv("empty.csv", tmp_path)


def test_extract_csv_invalid_extension(tmp_path):
    """Reject files that are not CSV files."""
    with pytest.raises(ValueError, match="Only CSV"):
        extract_csv("sample.txt", tmp_path)


def test_extract_csv_directory_path_rejected(tmp_path):
    """Reject directory paths instead of filenames."""
    with pytest.raises(ValueError, match="filename"):
        extract_csv("folder/sample.csv", tmp_path)


def test_extract_individual_datasets(tmp_path):
    """Extract customers, products, and sales independently."""
    (tmp_path / "customers.csv").write_text("customer_id\n1\n")
    (tmp_path / "products.csv").write_text("product_id\n1\n")
    (tmp_path / "sales.csv").write_text("sale_id\n1\n")

    assert len(extract_customers(tmp_path)) == 1
    assert len(extract_products(tmp_path)) == 1
    assert len(extract_sales(tmp_path)) == 1


def test_extract_all_datasets(tmp_path):
    """Extract all three datasets together."""
    (tmp_path / "customers.csv").write_text("customer_id\n1\n")
    (tmp_path / "products.csv").write_text("product_id\n1\n")
    (tmp_path / "sales.csv").write_text("sale_id\n1\n")

    result = extract_all(tmp_path)

    assert set(result.keys()) == {"customers", "products", "sales"}
    assert len(result["customers"]) == 1
    assert len(result["products"]) == 1
    assert len(result["sales"]) == 1
