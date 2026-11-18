



from pathlib import Path

import numpy as np
import pandas as pd


# Reproducible dataset generation
SEED = 42

CUSTOMER_COUNT = 5_000
PRODUCT_COUNT = 500
SALES_COUNT = 50_000

RNG = np.random.default_rng(SEED)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


def generate_customers():
    """Generate synthetic retail customer records."""

    first_names = [
        "James", "Mary", "John", "Patricia", "Robert",
        "Jennifer", "Michael", "Linda", "David", "Elizabeth",
        "Daniel", "Sarah", "Joseph", "Grace", "Samuel",
    ]

    last_names = [
        "Smith", "Johnson", "Brown", "Taylor", "Wilson",
        "Martin", "Anderson", "Thomas", "Jackson", "White",
    ]

    locations = {
        "Kenya": ["Nairobi", "Mombasa", "Kisumu", "Nakuru"],
        "United Kingdom": ["London", "Manchester", "Birmingham"],
        "United States": ["New York", "Chicago", "Los Angeles"],
        "Germany": ["Berlin", "Munich", "Hamburg"],
        "South Africa": ["Cape Town", "Johannesburg", "Durban"],
    }

    countries = list(locations.keys())
    records = []

    for customer_id in range(1, CUSTOMER_COUNT + 1):
        country = RNG.choice(countries)
        city = RNG.choice(locations[country])

        first = RNG.choice(first_names)
        last = RNG.choice(last_names)

        records.append({
            "customer_id": customer_id,
            "customer_name": f"{first} {last}",
            "email": (
                f"{first.lower()}.{last.lower()}{customer_id}"
                "@example.com"
            ),
            "city": city,
            "country": country,
        })

    return pd.DataFrame(records)


def generate_products():
    """Generate synthetic retail product records."""

    categories = {
        "Electronics": ["Laptop", "Phone", "Headphones", "Monitor"],
        "Clothing": ["T-Shirt", "Jeans", "Jacket", "Shoes"],
        "Home": ["Chair", "Table", "Lamp", "Sofa"],
        "Books": ["Novel", "Textbook", "Journal", "Biography"],
        "Food": ["Coffee", "Tea", "Rice", "Cooking Oil"],
        "Sports": ["Football", "Yoga Mat", "Dumbbells", "Bicycle"],
    }

    records = []

    for product_id in range(1, PRODUCT_COUNT + 1):
        category = RNG.choice(list(categories.keys()))
        product_type = RNG.choice(categories[category])

        records.append({
            "product_id": product_id,
            "product_name": f"{product_type} Model {product_id:03d}",
            "category": category,
            "unit_price": round(
                float(RNG.uniform(5, 1500)), 2
            ),
        })

    return pd.DataFrame(records)


def generate_sales(customers, products):
    """Generate synthetic retail sales transactions."""

    customer_ids = customers["customer_id"].to_numpy()
    product_ids = products["product_id"].to_numpy()

    selected_customers = RNG.choice(
        customer_ids, size=SALES_COUNT
    )

    selected_products = RNG.choice(
        product_ids, size=SALES_COUNT
    )

    quantities = RNG.integers(1, 11, size=SALES_COUNT)

    product_prices = products.set_index(
        "product_id"
    )["unit_price"]

    unit_prices = product_prices.loc[
        selected_products
    ].to_numpy()

    total_amounts = np.round(
        quantities * unit_prices, 2
    )

    start_date = pd.Timestamp("2023-01-01")
    random_days = RNG.integers(0, 1096, size=SALES_COUNT)

    sale_dates = (
        start_date + pd.to_timedelta(random_days, unit="D")
    )

    return pd.DataFrame({
        "sale_id": np.arange(1, SALES_COUNT + 1),
        "customer_id": selected_customers,
        "product_id": selected_products,
        "quantity": quantities,
        "total_amount": total_amounts,
        "sale_date": sale_dates.strftime("%Y-%m-%d"),
    })


def inject_quality_issues(customers, products, sales):
    """
    Introduce controlled data-quality issues.

    These issues are intentional and will be handled
    by later transformation and validation stages.
    """

    # Customer issues
    customers["email"] = customers["email"].astype("object")
    customers["city"] = customers["city"].astype("object")
    customers["customer_name"] = (
        customers["customer_name"].astype("object")
    )

    idx = RNG.choice(
        customers.index, size=150, replace=False
    )
    customers.loc[idx, "email"] = None

    idx = RNG.choice(
        customers.index, size=75, replace=False
    )
    customers.loc[idx, "city"] = None

    idx = RNG.choice(
        customers.index, size=50, replace=False
    )
    customers.loc[idx, "customer_name"] = (
        customers.loc[idx, "customer_name"].str.upper()
    )

    idx = RNG.choice(
        customers.index, size=25, replace=False
    )
    customers.loc[idx, "customer_name"] = (
        "  " + customers.loc[idx, "customer_name"] + "  "
    )

    # Product issues
    products["category"] = products["category"].astype("object")
    products["unit_price"] = products["unit_price"].astype("object")
    products["product_name"] = (
        products["product_name"].astype("object")
    )

    idx = RNG.choice(
        products.index, size=10, replace=False
    )
    products.loc[idx, "category"] = None

    idx = RNG.choice(
        products.index, size=5, replace=False
    )
    products.loc[idx, "unit_price"] = -10.00

    idx = RNG.choice(
        products.index, size=5, replace=False
    )
    products.loc[idx, "unit_price"] = "not_a_price"

    idx = RNG.choice(
        products.index, size=15, replace=False
    )
    products.loc[idx, "product_name"] = (
        products.loc[idx, "product_name"].str.lower()
    )

    # Sales issues
    sales["quantity"] = sales["quantity"].astype("object")
    sales["total_amount"] = sales["total_amount"].astype("object")

    idx = RNG.choice(
        sales.index, size=100, replace=False
    )
    sales.loc[idx, "quantity"] = None

    idx = RNG.choice(
        sales.index, size=50, replace=False
    )
    sales.loc[idx, "quantity"] = 0

    idx = RNG.choice(
        sales.index, size=25, replace=False
    )
    sales.loc[idx, "quantity"] = -2

    idx = RNG.choice(
        sales.index, size=10, replace=False
    )
    sales.loc[idx, "quantity"] = "invalid"

    idx = RNG.choice(
        sales.index, size=100, replace=False
    )
    sales.loc[idx, "total_amount"] = None

    idx = RNG.choice(
        sales.index, size=25, replace=False
    )
    sales.loc[idx, "total_amount"] = -50.00

    idx = RNG.choice(
        sales.index, size=10, replace=False
    )
    sales.loc[idx, "total_amount"] = "unknown"

    idx = RNG.choice(
        sales.index, size=50, replace=False
    )
    sales.loc[idx, "sale_date"] = None

    # Mixed date formats
    idx = RNG.choice(
        sales.index, size=100, replace=False
    )
    parsed_dates = pd.to_datetime(
        sales.loc[idx, "sale_date"],
        errors="coerce"
    )
    sales.loc[idx, "sale_date"] = (
        parsed_dates.dt.strftime("%d/%m/%Y")
    )

    # Invalid foreign-key references
    idx = RNG.choice(
        sales.index, size=10, replace=False
    )
    sales.loc[idx, "customer_id"] = 9999999

    idx = RNG.choice(
        sales.index, size=10, replace=False
    )
    sales.loc[idx, "product_id"] = 9999999

    # Append exact duplicate records
    customer_duplicates = customers.sample(
        n=25, random_state=SEED
    )
    product_duplicates = products.sample(
        n=5, random_state=SEED
    )
    sales_duplicates = sales.sample(
        n=50, random_state=SEED
    )

    customers = pd.concat(
        [customers, customer_duplicates],
        ignore_index=True
    )

    products = pd.concat(
        [products, product_duplicates],
        ignore_index=True
    )

    sales = pd.concat(
        [sales, sales_duplicates],
        ignore_index=True
    )

    return customers, products, sales


def main():
    """Generate and save all raw datasets."""

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    print("Generating customers...")
    customers = generate_customers()

    print("Generating products...")
    products = generate_products()

    print("Generating sales...")
    sales = generate_sales(customers, products)

    print("Introducing controlled data-quality issues...")
    customers, products, sales = inject_quality_issues(
        customers, products, sales
    )

    customers.to_csv(
        RAW_DATA_DIR / "customers.csv", index=False
    )

    products.to_csv(
        RAW_DATA_DIR / "products.csv", index=False
    )

    sales.to_csv(
        RAW_DATA_DIR / "sales.csv", index=False
    )

    print("\nDataset generation completed.")
    print(f"Customers: {len(customers):,} records")
    print(f"Products:  {len(products):,} records")
    print(f"Sales:     {len(sales):,} records")
    print(f"Output directory: {RAW_DATA_DIR}")


if __name__ == "__main__":
    main()
