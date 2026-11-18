


import logging
from pathlib import Path
from typing import Dict, Optional

import pandas as pd


# Resolve the project root independently of the terminal's location.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

logger = logging.getLogger(__name__)


def extract_csv(
    filename: str,
    data_dir: Optional[Path] = None,
) -> pd.DataFrame:
    """
    Extract a CSV file into a Pandas DataFrame.

    Args:
        filename: Name of the CSV file.
        data_dir: Directory containing the raw CSV files.

    Returns:
        DataFrame containing the extracted records.

    Raises:
        ValueError: If the filename is invalid or the CSV has no records.
        FileNotFoundError: If the requested file does not exist.
        pd.errors.ParserError: If the CSV cannot be parsed.
    """

    if not filename.lower().endswith(".csv"):
        raise ValueError("Only CSV files are supported.")

    if Path(filename).name != filename:
        raise ValueError("Provide a filename, not a directory path.")

    source_dir = Path(data_dir) if data_dir else DEFAULT_RAW_DATA_DIR
    file_path = source_dir / filename

    if not file_path.is_file():
        logger.error("Source file not found: %s", file_path)
        raise FileNotFoundError(
            f"Source CSV file not found: {file_path}"
        )

    if file_path.stat().st_size == 0:
        logger.error("Source file is empty: %s", file_path)
        raise ValueError(f"Source CSV file is empty: {filename}")

    try:
        dataframe = pd.read_csv(file_path, encoding="utf-8-sig")

    except pd.errors.EmptyDataError as exc:
        logger.error("CSV contains no readable data: %s", filename)
        raise ValueError(
            f"CSV contains no readable data: {filename}"
        ) from exc

    except pd.errors.ParserError:
        logger.exception("Failed to parse CSV: %s", filename)
        raise

    if dataframe.empty:
        logger.warning("CSV contains headers but no records: %s", filename)
        raise ValueError(
            f"CSV contains no records: {filename}"
        )

    logger.info(
        "Successfully extracted %s: %s records, %s columns",
        filename,
        len(dataframe),
        len(dataframe.columns),
    )

    return dataframe


def extract_customers(
    data_dir: Optional[Path] = None,
) -> pd.DataFrame:
    """Extract customer records."""
    return extract_csv("customers.csv", data_dir)


def extract_products(
    data_dir: Optional[Path] = None,
) -> pd.DataFrame:
    """Extract product records."""
    return extract_csv("products.csv", data_dir)


def extract_sales(
    data_dir: Optional[Path] = None,
) -> pd.DataFrame:
    """Extract sales records."""
    return extract_csv("sales.csv", data_dir)


def extract_all(
    data_dir: Optional[Path] = None,
) -> Dict[str, pd.DataFrame]:
    """
    Extract all three retail datasets.

    Returns:
        Dictionary containing customers, products, and sales DataFrames.
    """

    logger.info("Starting raw data extraction")

    datasets = {
        "customers": extract_customers(data_dir),
        "products": extract_products(data_dir),
        "sales": extract_sales(data_dir),
    }

    total_records = sum(
        len(dataframe) for dataframe in datasets.values()
    )

    logger.info(
        "Extraction completed successfully. Total records: %s",
        total_records,
    )

    return datasets


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    extracted_data = extract_all()

    for name, dataframe in extracted_data.items():
        print(f"{name}: {len(dataframe):,} records")
