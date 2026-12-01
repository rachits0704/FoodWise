import pandas as pd
from pathlib import Path

# Locate the project folder
base_path = Path(__file__).resolve().parent

# Load the three saved CSV files
daily = pd.read_csv(
    base_path / "data" / "processed" /
    "historical_daily_sales.csv"
)

historical = pd.read_csv(
    base_path / "data" / "processed" /
    "historical_sales_long.csv"
)

demo = pd.read_csv(
    base_path / "data" / "simulated" /
    "sales_demo.csv"
)

# Verify historical daily sales
print("\n--- HISTORICAL DAILY SALES ---")
print("Total rows:", len(daily))
print("Total columns:", len(daily.columns))
print("Missing values:", daily.isnull().sum().sum())
print("Total portions:", daily.iloc[:, 1:].sum().sum())

# Verify historical long-format sales
print("\n--- HISTORICAL LONG FORMAT ---")
print("Total rows:", len(historical))
print("Total columns:", len(historical.columns))
print("Missing values:", historical.isnull().sum().sum())
print("Total portions:", historical["quantity_sold"].sum())
print("Zero-sales records:",
      (historical["quantity_sold"] == 0).sum())

# Verify demonstration sales
print("\n--- DEMONSTRATION SALES ---")
print("Total rows:", len(demo))
print("Total columns:", len(demo.columns))
print("Missing values:", demo.isnull().sum().sum())
print("Total portions:", demo["quantity_sold"].sum())
print("Price source:", demo["price_source"].unique())

print(
    "Simulated revenue: £",
    format(demo["total_revenue"].sum(), ",.2f"),
    sep=""
)

# Verify consistency between datasets
assert daily.shape == (760, 8)
assert historical.shape == (5320, 3)
assert demo.shape == (5320, 6)

for dataset in [daily, historical, demo]:
    assert dataset.isnull().sum().sum() == 0

assert daily["sale_date"].is_unique
assert not historical.duplicated(
    ["sale_date", "food_name"]
).any()

# Compare daily and long-format quantities
expected = daily.melt(
    id_vars=["sale_date"],
    var_name="food_name",
    value_name="quantity_sold"
)

keys = ["sale_date", "food_name"]

pd.testing.assert_frame_equal(
    expected.sort_values(keys).reset_index(drop=True),
    historical.sort_values(keys).reset_index(drop=True)
)

# Confirm demonstration quantities are unchanged
pd.testing.assert_frame_equal(
    historical,
    demo[historical.columns]
)

assert historical["quantity_sold"].sum() == 95429
assert (historical["quantity_sold"] == 0).sum() == 56
assert (historical["quantity_sold"] >= 0).all()
assert (demo["price_source"] == "Simulated").all()

assert (
    (demo["quantity_sold"] * demo["unit_price"]).round(2)
    == demo["total_revenue"]
).all()

assert round(demo["total_revenue"].sum(), 2) == 1192185.50

print("\n--- FINAL VERIFICATION ---")
print("All dataset checks passed successfully!")