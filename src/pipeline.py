



"""Orchestrate the end-to-end retail sales ETL pipeline."""

import logging
import time

from src.extract import extract_all
from src.transform import transform_all
from src.validate import validate_all, print_validation_report
from src.load import load_all, print_load_summary


logger = logging.getLogger(__name__)


def run_pipeline():
    """Execute extraction, transformation, validation and loading."""

    start_time = time.time()

    print("\n" + "=" * 55)
    print("       RETAIL SALES ETL PIPELINE")
    print("=" * 55)

    try:
        # STEP 1: EXTRACT
        print("\nSTEP 1: EXTRACTING RAW DATA")
        logger.info("Starting extraction")

        raw_datasets = extract_all()

        for name, dataframe in raw_datasets.items():
            print(f"{name.capitalize():12} Extracted: {len(dataframe):,}")

        logger.info("Extraction completed successfully")

        # STEP 2: TRANSFORM
        print("\nSTEP 2: TRANSFORMING DATA")
        logger.info("Starting transformation")

        transform_result = transform_all(raw_datasets)

        cleaned_datasets = transform_result["cleaned"]
        rejected_datasets = transform_result["rejected"]

        for name, dataframe in cleaned_datasets.items():
            rejected_count = len(rejected_datasets[name])

            print(
                f"{name.capitalize():12} "
                f"Cleaned: {len(dataframe):,} | "
                f"Rejected: {rejected_count:,}"
            )

        logger.info("Transformation completed successfully")

        # STEP 3: VALIDATE
        print("\nSTEP 3: VALIDATING CLEANED DATA")
        logger.info("Starting validation")

        validation_report = validate_all(
            cleaned_datasets,
            raise_on_error=True
        )

        print_validation_report(validation_report)

        logger.info("Validation completed successfully")

        # STEP 4: LOAD
        print("\nSTEP 4: LOADING DATA INTO SUPABASE")
        logger.info("Starting database loading")

        load_results = load_all(cleaned_datasets)

        print_load_summary(load_results)

        logger.info("Database loading completed successfully")

        # FINAL SUMMARY
        elapsed_time = time.time() - start_time

        print("\n" + "=" * 55)
        print("             PIPELINE SUMMARY")
        print("=" * 55)

        print(f"Total raw records:       {sum(len(df) for df in raw_datasets.values()):,}")
        print(f"Total cleaned records:   {sum(len(df) for df in cleaned_datasets.values()):,}")
        print(f"Total rejected records:  {sum(len(df) for df in rejected_datasets.values()):,}")
        print(f"Total inserted records:  {sum(r['inserted'] for r in load_results.values()):,}")
        print(f"Execution time:          {elapsed_time:.2f} seconds")
        print("Pipeline status:         SUCCESS")
        print("=" * 55)

        logger.info("ETL pipeline completed successfully in %.2f seconds", elapsed_time)

        return {
            "status": "SUCCESS",
            "extracted": raw_datasets,
            "cleaned": cleaned_datasets,
            "rejected": rejected_datasets,
            "validation": validation_report,
            "loaded": load_results,
            "execution_time": elapsed_time,
        }

    except Exception:
        elapsed_time = time.time() - start_time

        logger.exception("ETL pipeline failed")

        print("\n" + "=" * 55)
        print("PIPELINE FAILED")
        print(f"Execution time: {elapsed_time:.2f} seconds")
        print("Check the error details above.")
        print("=" * 55)

        raise


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )

    run_pipeline()
