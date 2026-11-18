




"""Load validated retail datasets into Supabase PostgreSQL."""

import logging
from pathlib import Path

import pandas as pd
from sqlalchemy.dialects.postgresql import insert as pg_insert

from src.database import SessionLocal
from src.models import Customer, Product, Sale
from src.validate import validate_all


logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

BATCH_SIZE = 1000

# Define the database model, primary key and permitted columns
# for each dataset.
DATASET_CONFIG = {
    "customers": {
        "model": Customer,
        "primary_key": "customer_id",
        "columns": [
            "customer_id",
            "customer_name",
            "email",
            "city",
            "country",
        ],
    },
    "products": {
        "model": Product,
        "primary_key": "product_id",
        "columns": [
            "product_id",
            "product_name",
            "category",
            "unit_price",
        ],
    },
    "sales": {
        "model": Sale,
        "primary_key": "sale_id",
        "columns": [
            "sale_id",
            "customer_id",
            "product_id",
            "quantity",
            "total_amount",
            "sale_date",
        ],
    },
}


def _normalise_value(value, column_name):
    """Convert Pandas and NumPy values into database-friendly values."""

    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        value = value.item()

    if column_name == "sale_date":
        return pd.to_datetime(value, errors="raise").to_pydatetime()

    return value


def _prepare_records(dataframe, columns):
    """Convert a DataFrame into database-ready dictionaries."""

    missing_columns = set(columns) - set(dataframe.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {sorted(missing_columns)}"
        )

    records = []

    for row in dataframe[columns].to_dict(orient="records"):
        record = {
            column: _normalise_value(value, column)
            for column, value in row.items()
        }
        records.append(record)

    return records


def _insert_records(
    session,
    dataset_name,
    dataframe,
    batch_size=BATCH_SIZE,
):
    """Insert records in batches, skipping existing primary keys."""

    config = DATASET_CONFIG[dataset_name]
    model = config["model"]
    primary_key = config["primary_key"]

    records = _prepare_records(dataframe, config["columns"])

    inserted_count = 0
    skipped_count = 0
    total_records = len(records)

    print(f"\nLoading {dataset_name} ({total_records:,} records)...")

    for start in range(0, total_records, batch_size):
        batch = records[start:start + batch_size]

        statement = (
            pg_insert(model.__table__)
            .values(batch)
            .on_conflict_do_nothing(
                index_elements=[primary_key]
            )
        )

        result = session.execute(statement)

        inserted = result.rowcount or 0
        skipped = len(batch) - inserted

        inserted_count += inserted
        skipped_count += skipped

        logger.info(
            "%s batch processed: %s inserted, %s skipped",
            dataset_name,
            inserted,
            skipped,
        )

    result_summary = {
        "inserted": inserted_count,
        "skipped": skipped_count,
    }

    print(
        f"{dataset_name.capitalize():12} "
        f"Inserted: {inserted_count:>7,} | "
        f"Skipped: {skipped_count:>7,}"
    )

    logger.info(
        "%s loading complete: %s inserted, %s skipped",
        dataset_name,
        inserted_count,
        skipped_count,
    )

    return result_summary


def load_all(datasets, batch_size=BATCH_SIZE):
    """
    Validate and load all datasets in one transaction.

    Customers and products are loaded before sales to satisfy
    foreign-key constraints.
    """

    if batch_size < 1:
        raise ValueError("batch_size must be greater than zero.")

    expected_datasets = set(DATASET_CONFIG)

    if not isinstance(datasets, dict) or set(datasets) != expected_datasets:
        raise ValueError(
            "Expected exactly these datasets: "
            + ", ".join(sorted(expected_datasets))
        )

    if SessionLocal is None:
        raise RuntimeError(
            "Database is not configured. Check your .env file."
        )

    print("\n" + "=" * 50)
    print("       SUPABASE POSTGRESQL DATA LOAD")
    print("=" * 50)

    print("\nStep 1: Validating datasets...")

    validate_all(datasets, raise_on_error=True)

    print("Validation successful.")

    session = None

    try:
        print("\nStep 2: Connecting to Supabase PostgreSQL...")

        session = SessionLocal()

        print("Database session established.")

        results = {}

        print("\nStep 3: Loading datasets...")

        with session.begin():
            # Load parent tables before the sales table.
            for dataset_name in ("customers", "products", "sales"):
                results[dataset_name] = _insert_records(
                    session=session,
                    dataset_name=dataset_name,
                    dataframe=datasets[dataset_name],
                    batch_size=batch_size,
                )

        # Reaching this point means the transaction committed.
        print("\nAll datasets committed successfully.")

        logger.info("All datasets loaded successfully.")

        return results

    except Exception as error:
        print(f"\nDATA LOAD FAILED: {error}")

        logger.exception(
            "Database loading failed. Transaction rolled back."
        )

        raise

    finally:
        if session is not None:
            session.close()


def load_from_csv(data_dir=DEFAULT_PROCESSED_DATA_DIR):
    """Load cleaned CSV files from the processed data directory."""

    data_dir = Path(data_dir)

    filenames = {
        "customers": "customers_clean.csv",
        "products": "products_clean.csv",
        "sales": "sales_clean.csv",
    }

    datasets = {}

    print("\nReading processed CSV datasets...")

    for dataset_name, filename in filenames.items():
        file_path = data_dir / filename

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Processed dataset not found: {file_path}"
            )

        datasets[dataset_name] = pd.read_csv(file_path)

        print(
            f"Loaded {filename}: "
            f"{len(datasets[dataset_name]):,} records"
        )

    return load_all(datasets)


def print_load_summary(results):
    """Display the final database loading summary."""

    total_inserted = sum(
        result["inserted"] for result in results.values()
    )

    total_skipped = sum(
        result["skipped"] for result in results.values()
    )

    print("\n" + "=" * 50)
    print("          POSTGRESQL DATA LOAD SUMMARY")
    print("=" * 50)

    for dataset_name, counts in results.items():
        print(
            f"{dataset_name.capitalize():12} "
            f"Inserted: {counts['inserted']:>7,} | "
            f"Skipped: {counts['skipped']:>7,}"
        )

    print("-" * 50)
    print(f"Total inserted: {total_inserted:,}")
    print(f"Total skipped:  {total_skipped:,}")
    print("Status: SUCCESS")
    print("=" * 50)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    results = load_from_csv()
    print_load_summary(results)
