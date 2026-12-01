import pandas as pd
from pathlib import Path

# Locate the Mendeley dataset
file_path = Path(__file__).resolve().parent / "data" / "raw" / "data_preprocessed.csv"

# Load the dataset
df = pd.read_csv(file_path, sep=";")

# Display dataset dimensions
print("\n--- DATASET DIMENSIONS ---")
print("Total rows:", df.shape[0])
print("Total columns:", df.shape[1])

# Display the first five rows
print("\n--- FIRST FIVE ROWS ---")
print(df.head())

# Display all column names
print("\n--- COLUMN NAMES ---")
for column in df.columns:
    print(column)

# Display dataset information
print("\n--- DATASET INFORMATION ---")
df.info()

# Display total missing values
print("\n--- MISSING VALUES ---")
print("Total missing values:", df.isnull().sum().sum())


# Identify useful sales columns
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

# Check whether all required columns exist
print("\n--- REQUIRED SALES COLUMNS ---")

missing_columns = []

for column in sales_columns:
    if column in df.columns:
        print(column, "- Found")
    else:
        print(column, "- Not Found")
        missing_columns.append(column)

# Display selected sales data
if not missing_columns:
    sales_data = df[sales_columns].copy()

    print("\n--- SELECTED SALES DATA ---")
    print(sales_data.head(10).to_string(index=False))

    print("\n--- SELECTED DATA DIMENSIONS ---")
    print("Total rows:", sales_data.shape[0])
    print("Total columns:", sales_data.shape[1])

else:
    print("\nSome required columns are missing.")
# Check dataset quality
print("\n--- DATA QUALITY CHECK ---")

# Convert dates into a standard format
sales_data["DEMAND_DATE"] = pd.to_datetime(
    sales_data["DEMAND_DATE"],
    format="%m.%d.%Y",
    errors="coerce"
)

# Select food product columns
food_columns = sales_columns[1:]

# Check date range
print("\n--- DATE RANGE ---")
print("Start date:", sales_data["DEMAND_DATE"].min())
print("End date:", sales_data["DEMAND_DATE"].max())

# Check missing values
print("\n--- MISSING VALUES ---")
print(sales_data.isnull().sum())

# Check duplicate records
print("\n--- DUPLICATE RECORDS ---")
print("Duplicate rows:", sales_data.duplicated().sum())

print(
    "Duplicate dates:",
    sales_data["DEMAND_DATE"].dropna().duplicated().sum()
)

# Check missing dates
all_dates = pd.date_range(
    start=sales_data["DEMAND_DATE"].min(),
    end=sales_data["DEMAND_DATE"].max()
)

missing_dates = all_dates.difference(
    sales_data["DEMAND_DATE"].dropna()
)

print("\n--- MISSING DATES ---")
print("Missing dates:", len(missing_dates))

# Check negative sales quantities
print("\n--- NEGATIVE SALES ---")
print((sales_data[food_columns] < 0).sum())

# Check zero sales quantities
print("\n--- ZERO SALES ---")
print((sales_data[food_columns] == 0).sum())

# Calculate total sales for each food product
print("\n--- TOTAL SALES BY FOOD ---")
print(sales_data[food_columns].sum())

# Calculate overall sales
print("\n--- OVERALL SALES ---")
print(
    "Total portions sold:",
    sales_data[food_columns].sum().sum()
)
