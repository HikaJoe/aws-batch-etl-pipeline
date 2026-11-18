


# aws-batch-etl-pipeline
A cloud-based batch ETL pipeline built with Python and AWS services (S3, EC2, RDS, IAM and CloudWatch) to extract, transform, validate and load sales data.


# To run the Project:
    # python3 -m venv .venv
    # source .venv/bin/activate
    # 
    # 
    # 
    # 

# Generate the CSV files
    # cd awl-batch-etl-pipeline
    # Run: python3 src/generate_data.py
    # 
    # 

# Verify generatition:
    # python3 -c "import pandas as pd; from pathlib import Path; p=Path('data/raw'); [(print(f'{f}: {len(pd.read_csv(p/f)):,} rows')) for f in ['customers.csv','products.csv','sales.csv']]"
    # 
    # 
    # 

# Extract Data.
    # python3 -m src.extract
    # 

# Verify Ectraction:
    # python3 -c "from src.extract import extract_all; data = extract_all(); print({name: df.shape for name, df in data.items()})"

# Run Tests:
    # python3 -m pytest tests/test_extract.py -v
    # 

#
# 
# 
# 