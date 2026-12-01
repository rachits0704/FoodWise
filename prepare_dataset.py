import pandas as pd
from pathlib import Path

# Locate the project folder
base_path = Path(__file__).resolve().parent

# Locate the original Mendeley dataset
file_path = base_path / "data" / "raw" / "data_preprocessed.csv"

# Load the original dataset
df = pd.read_csv(file_path, sep=";")

# Select required sales columns
sales_columns = [
    "DEMAND_DATE",
    "CALAMARI",
    "FISCH",
    "GARNELEN",
    "HAEHNCHEN",
    "KOEFTE",
    "LAMM",
    "STEAK"
]

# Create a separate copy of the selected data
sales_data = df[sales_columns].copy()

# Display selected data
print("\n--- DATA PREPARATION ---")
print("Total rows:", sales_data.shape[0])
print("Total columns:", sales_data.shape[1])

print("\n--- FIRST FIVE ROWS ---")
print(sales_data.head().to_string(index=False))

print("\nDataset loaded successfully!")


# Standardise the date format
sales_data["DEMAND_DATE"] = pd.to_datetime(
    sales_data["DEMAND_DATE"],
    format="%m.%d.%Y",
    errors="raise"
)

# Rename columns into English
sales_data = sales_data.rename(columns={
    "DEMAND_DATE": "sale_date",
    "CALAMARI": "Calamari",
    "FISCH": "Fish",
    "GARNELEN": "Prawns",
    "HAEHNCHEN": "Chicken",
    "KOEFTE": "Meatballs",
    "LAMM": "Lamb",
    "STEAK": "Steak"
})

# Sort records chronologically
sales_data = sales_data.sort_values(
    by="sale_date"
).reset_index(drop=True)

# Display standardised data
print("\n--- STANDARDISED SALES DATA ---")
print(sales_data.head(10).to_string(index=False))

# Verify date range
print("\n--- DATE RANGE ---")
print("Start date:", sales_data["sale_date"].min())
print("End date:", sales_data["sale_date"].max())

# Verify total sales
print("\n--- VERIFICATION ---")
print("Total rows:", len(sales_data))
print("Total portions sold:", sales_data.iloc[:, 1:].sum().sum())

print("\nData standardised successfully!")

# Convert wide format into long format
sales_long = sales_data.melt(
    id_vars=["sale_date"],
    var_name="food_name",
    value_name="quantity_sold"
)

# Sort records by date and food name
sales_long = sales_long.sort_values(
    by=["sale_date", "food_name"]
).reset_index(drop=True)

# Display transformed sales data
print("\n--- TRANSFORMED SALES DATA ---")
print(sales_long.head(14).to_string(index=False))

# Display dataset dimensions
print("\n--- TRANSFORMED DATA DIMENSIONS ---")
print("Total rows:", sales_long.shape[0])
print("Total columns:", sales_long.shape[1])

# Verify sales quantities
print("\n--- VERIFICATION ---")
print("Total portions sold:", sales_long["quantity_sold"].sum())

print(
    "Zero-sales records:",
    (sales_long["quantity_sold"] == 0).sum()
)

print(
    "Missing values:",
    sales_long.isnull().sum().sum()
)

print(
    "Duplicate records:",
    sales_long.duplicated(
        subset=["sale_date", "food_name"]
    ).sum()
)

print("\nData transformed successfully!")

# Define simulated selling prices in GBP
food_prices = {
    "Calamari": 8.50,
    "Fish": 12.50,
    "Prawns": 11.50,
    "Chicken": 10.50,
    "Meatballs": 9.50,
    "Lamb": 14.50,
    "Steak": 16.50
}

# Create a separate dataset for the sales demonstration
sales_demo = sales_long.copy()

# Assign simulated prices to each food product
sales_demo["unit_price"] = sales_demo["food_name"].map(
    food_prices
)

# Calculate simulated revenue
sales_demo["total_revenue"] = (
    sales_demo["quantity_sold"] *
    sales_demo["unit_price"]
).round(2)

# Display sales data with prices
print("\n--- SALES DATA WITH SIMULATED PRICES ---")
print(sales_demo.head(14).to_string(index=False))

# Verify the results
print("\n--- PRICE VERIFICATION ---")
print("Total records:", len(sales_demo))

print(
    "Missing prices:",
    sales_demo["unit_price"].isnull().sum()
)

print(
    "Total portions sold:",
    sales_demo["quantity_sold"].sum()
)

print(
    "Total simulated revenue: £",
    format(sales_demo["total_revenue"].sum(), ",.2f"),
    sep=""
)

print("\nSimulated prices added successfully!")

# Locate output folders
processed_path = base_path / "data" / "processed"
simulated_path = base_path / "data" / "simulated"

# Ensure output folders exist
processed_path.mkdir(parents=True, exist_ok=True)
simulated_path.mkdir(parents=True, exist_ok=True)

# Save historical daily sales for machine learning
sales_data.to_csv(
    processed_path / "historical_daily_sales.csv",
    index=False,
    date_format="%Y-%m-%d"
)

# Save historical sales in long format
sales_long.to_csv(
    processed_path / "historical_sales_long.csv",
    index=False,
    date_format="%Y-%m-%d"
)

# Label simulated financial information
sales_demo["price_source"] = "Simulated"

# Save demonstration sales data
sales_demo.to_csv(
    simulated_path / "sales_demo.csv",
    index=False,
    date_format="%Y-%m-%d",
    float_format="%.2f"
)

# Display confirmation
print("\n--- CSV FILES SAVED ---")

print("historical_daily_sales.csv - Saved")
print("historical_sales_long.csv - Saved")
print("sales_demo.csv - Saved")

print("\nAll CSV files saved successfully!")