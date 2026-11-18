



import pandas as pd
import pytest
from unittest.mock import patch

from src import pipeline


@pytest.fixture
def sample_data():
    dataframe = pd.DataFrame({"id": [1]})

    return {
        "customers": dataframe,
        "products": dataframe,
        "sales": dataframe,
    }


def test_pipeline_runs_all_stages(sample_data):
    cleaned = sample_data
    rejected = {
        "customers": pd.DataFrame(),
        "products": pd.DataFrame(),
        "sales": pd.DataFrame(),
    }
    load_results = {
        "customers": {"inserted": 1, "skipped": 0},
        "products": {"inserted": 1, "skipped": 0},
        "sales": {"inserted": 1, "skipped": 0},
    }

    with patch("src.pipeline.extract_all", return_value=sample_data), \
         patch(
             "src.pipeline.transform_all",
             return_value={"cleaned": cleaned, "rejected": rejected}
         ), \
         patch("src.pipeline.validate_all", return_value={"passed": 15}), \
         patch("src.pipeline.print_validation_report"), \
         patch("src.pipeline.load_all", return_value=load_results), \
         patch("src.pipeline.print_load_summary"):

        result = pipeline.run_pipeline()

    assert result["status"] == "SUCCESS"
    assert result["loaded"] == load_results


def test_validation_failure_prevents_loading(sample_data):
    with patch("src.pipeline.extract_all", return_value=sample_data), \
         patch(
             "src.pipeline.transform_all",
             return_value={
                 "cleaned": sample_data,
                 "rejected": sample_data,
             }
         ), \
         patch(
             "src.pipeline.validate_all",
             side_effect=ValueError("Validation failed")
         ), \
         patch("src.pipeline.print_validation_report"), \
         patch("src.pipeline.load_all") as mock_load:

        with pytest.raises(ValueError, match="Validation failed"):
            pipeline.run_pipeline()

        mock_load.assert_not_called()


def test_extraction_failure_stops_pipeline():
    with patch(
        "src.pipeline.extract_all",
        side_effect=FileNotFoundError("Raw data missing")
    ), patch("src.pipeline.transform_all") as mock_transform, \
         patch("src.pipeline.load_all") as mock_load:

        with pytest.raises(FileNotFoundError):
            pipeline.run_pipeline()

        mock_transform.assert_not_called()
        mock_load.assert_not_called()
