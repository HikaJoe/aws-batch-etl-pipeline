




import pandas as pd
import pytest

from unittest.mock import MagicMock, patch

from src.load import load_all, load_from_csv


@pytest.fixture
def valid_datasets():
    """Provide small valid datasets for loader tests."""

    customers = pd.DataFrame([
        {
            "customer_id": 1,
            "customer_name": "John Doe",
            "email": "john@example.com",
            "city": "Nairobi",
            "country": "Kenya",
        }
    ])

    products = pd.DataFrame([
        {
            "product_id": 101,
            "product_name": "Laptop",
            "category": "Electronics",
            "unit_price": 1200.00,
        }
    ])

    sales = pd.DataFrame([
        {
            "sale_id": 1001,
            "customer_id": 1,
            "product_id": 101,
            "quantity": 2,
            "total_amount": 2400.00,
            "sale_date": pd.Timestamp("2026-01-15"),
        }
    ])

    return {
        "customers": customers,
        "products": products,
        "sales": sales,
    }


def mock_successful_session(inserted_per_call=1):
    """Create a mocked SQLAlchemy session and transaction."""

    session = MagicMock()
    transaction = MagicMock()

    session.begin.return_value = transaction
    transaction.__enter__.return_value = transaction
    transaction.__exit__.return_value = False

    session.execute.return_value.rowcount = inserted_per_call

    return session


@patch("src.load.validate_all")
@patch("src.load.SessionLocal")
def test_load_all_loads_datasets_in_order(
    mock_session_local,
    mock_validate,
    valid_datasets,
):
    """Customers and products must load before sales."""

    session = mock_successful_session()
    mock_session_local.return_value = session

    results = load_all(valid_datasets)

    assert mock_validate.called
    assert mock_validate.call_args.kwargs["raise_on_error"] is True

    assert session.execute.call_count == 3

    assert list(results.keys()) == [
        "customers",
        "products",
        "sales",
    ]

    assert results["customers"]["inserted"] == 1
    assert results["products"]["inserted"] == 1
    assert results["sales"]["inserted"] == 1

    session.close.assert_called_once()


@patch("src.load.validate_all")
@patch("src.load.SessionLocal")
def test_load_all_skips_existing_records(
    mock_session_local,
    mock_validate,
    valid_datasets,
):
    """Existing primary keys should not be inserted again."""

    session = mock_successful_session(inserted_per_call=0)
    mock_session_local.return_value = session

    results = load_all(valid_datasets)

    for dataset_name in ("customers", "products", "sales"):
        assert results[dataset_name]["inserted"] == 0
        assert results[dataset_name]["skipped"] == 1


@patch("src.load.validate_all")
@patch("src.load.SessionLocal")
def test_validation_failure_prevents_loading(
    mock_session_local,
    mock_validate,
    valid_datasets,
):
    """Invalid data must never reach the database."""

    from src.validate import DataValidationError

    mock_validate.side_effect = DataValidationError(
        "Validation failed"
    )

    with pytest.raises(DataValidationError):
        load_all(valid_datasets)

    mock_session_local.assert_not_called()


@patch("src.load.validate_all")
@patch("src.load.SessionLocal")
def test_database_error_rolls_back_transaction(
    mock_session_local,
    mock_validate,
    valid_datasets,
):
    """Database failures must roll back the transaction."""

    session = MagicMock()
    transaction = MagicMock()

    session.begin.return_value = transaction
    transaction.__enter__.return_value = transaction
    transaction.__exit__.return_value = False

    session.execute.side_effect = RuntimeError(
        "Database connection failed"
    )

    mock_session_local.return_value = session

    with pytest.raises(RuntimeError):
        load_all(valid_datasets)

    transaction.__exit__.assert_called_once()
    assert transaction.__exit__.call_args.args[0] is RuntimeError

    session.rollback.assert_not_called()
    session.close.assert_called_once()


def test_invalid_batch_size_raises_error(valid_datasets):
    """Batch size must be greater than zero."""

    with pytest.raises(ValueError):
        load_all(valid_datasets, batch_size=0)


def test_missing_dataset_raises_error(valid_datasets):
    """All three datasets are required."""

    incomplete_datasets = {
        "customers": valid_datasets["customers"],
        "products": valid_datasets["products"],
    }

    with pytest.raises(ValueError):
        load_all(incomplete_datasets)


def test_load_from_csv_missing_file(tmp_path):
    """Missing processed CSV files must raise an error."""

    with pytest.raises(FileNotFoundError):
        load_from_csv(tmp_path)
