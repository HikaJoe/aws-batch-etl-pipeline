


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

# Run the data transformation module:
    # python3 -m src.transform
    # 

# Inspect why sales records were rejected:
    # python3 -c "import pandas as pd; df = pd.read_csv('data/processed/rejected/sales_rejected.csv'); print(df['rejection_reason'].value_counts().to_string())"
    # 
    # 

# Verify that the cleaned datasets contain no duplicate primary keys:
    # python3 -c "import pandas as pd; files = {'customers': 'data/processed/customers_clean.csv', 'products': 'data/processed/products_clean.csv', 'sales': 'data/processed/sales_clean.csv'}; keys = {'customers': 'customer_id', 'products': 'product_id', 'sales': 'sale_id'}; [print(name, 'duplicate IDs:', df[keys[name]].duplicated().sum()) for name, path in files.items() for df in [pd.read_csv(path)]]"
    # 

# Transformation tests:
    # python3 -m pytest tests/test_transform.py -v

# Validate cleaned data:
    # python3 -m src.validate

# Validation tests:
    # python3 -m pytest tests/test_validate.py -v

#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#