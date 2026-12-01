import pandas as pd
import mysql.connector
from getpass import getpass
from pathlib import Path

# Locate the project folder
base_path = Path(__file__).resolve().parent

# Locate the demonstration sales dataset
file_path = base_path / "data" / "simulated" / "sales_demo.csv"

# Load the dataset
sales_data = pd.read_csv(file_path)

# Display dataset information
print("\n--- SALES DATA IMPORT ---")

print("Total records:", len(sales_data))
print("Total columns:", len(sales_data.columns))

# Display the first five records
print("\n--- FIRST FIVE RECORDS ---")
print(sales_data.head().to_string(index=False))

# Display total sales quantities
print("\nTotal portions sold:", sales_data["quantity_sold"].sum())

# Display simulated revenue
print(
    "Total simulated revenue:",
    f"£{sales_data['total_revenue'].sum():,.2f}"
)

print("\nDataset loaded successfully!")

# Validate the dataset before importing
assert len(sales_data) == 5320
assert sales_data.isnull().sum().sum() == 0
assert sales_data["quantity_sold"].sum() == 95429
assert (sales_data["quantity_sold"] >= 0).all()
assert (sales_data["quantity_sold"] % 1 == 0).all()
assert (sales_data["quantity_sold"] == 0).sum() == 56
assert (sales_data["unit_price"] >= 0).all()
assert (sales_data["price_source"] == "Simulated").all()
assert not sales_data.duplicated(
    subset=["sale_date", "food_name"]
).any()

# Convert sales dates
sales_data["sale_date"] = pd.to_datetime(
    sales_data["sale_date"],
    format="%Y-%m-%d"
).dt.date

# Mendeley Demo Restaurant ID
restaurant_id = 2

# Ask for the database password
db_password = getpass("Enter FoodWise MySQL password: ")

# Connect to MySQL
connection = mysql.connector.connect(
    host="localhost",
    user="foodwise_user",
    password=db_password,
    database="foodwise"
)

cursor = connection.cursor()

try:
    # Verify the destination restaurant
    cursor.execute(
        """
        SELECT restaurant_name
        FROM restaurants
        WHERE restaurant_id = %s
        """,
        (restaurant_id,)
    )

    restaurant = cursor.fetchone()

    if restaurant != ("Mendeley Demo Restaurant",):
        raise ValueError("Incorrect destination restaurant.")

    print("\nConnected to MySQL successfully!")
    print("Import destination:", restaurant[0])

    # Prevent duplicate imports
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM sales
        WHERE restaurant_id = %s
        """,
        (restaurant_id,)
    )

    existing_records = cursor.fetchone()[0]

    if existing_records > 0:
        print("\nSales records already exist for this restaurant.")
        print("Import cancelled to prevent duplicate records.")

    else:
        # Prepare the sales records
        records = []

        for row in sales_data.itertuples(index=False):
            records.append(
                (
                    restaurant_id,
                    row.food_name,
                    int(row.quantity_sold),
                    f"{row.unit_price:.2f}",
                    row.sale_date,
                    "Mendeley",
                    "Simulated"
                )
            )

        # Insert sales records
        insert_query = """
            INSERT INTO sales
            (
                restaurant_id,
                food_name,
                quantity_sold,
                unit_price,
                sale_date,
                data_source,
                price_source
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        cursor.executemany(insert_query, records)

        imported_records = cursor.rowcount

        if imported_records != len(records):
            raise ValueError("Imported record count does not match.")

        connection.commit()

        print("\n--- IMPORT RESULTS ---")
        print("Restaurant ID:", restaurant_id)
        print("Records imported:", imported_records)
        print("Data source: Mendeley")
        print("Price source: Simulated")
        print("\nSales data imported successfully!")

except Exception as error:
    connection.rollback()
    print("\nImport failed:", error)

finally:
    cursor.close()
    connection.close()
    print("Database connection closed.")