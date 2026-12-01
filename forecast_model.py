import pandas as pd
from pathlib import Path

# Define the project directory
BASE_DIR = Path(__file__).resolve().parent

# Define the historical dataset path
DATA_PATH = (
    BASE_DIR / "data" / "processed"
    / "historical_sales_long.csv"
)

# Load historical sales data
sales_data = pd.read_csv(
    DATA_PATH,
    parse_dates=["sale_date"]
)

# Display dataset information
print("\n--- DEMAND FORECASTING ---")

print("Total records:", len(sales_data))
print("Total columns:", len(sales_data.columns))

# Display the first ten records
print("\n--- FIRST TEN RECORDS ---")
print(sales_data.head(10).to_string(index=False))

# Display available food items
print("\n--- AVAILABLE FOOD ITEMS ---")

for food in sorted(sales_data["food_name"].unique()):
    print(food)

# Display historical date range
print("\n--- DATE RANGE ---")

print("Start date:", sales_data["sale_date"].min())
print("End date:", sales_data["sale_date"].max())

print("\nHistorical dataset loaded successfully!")

# Exploratory Data Analysis
print("\n--- EXPLORATORY DATA ANALYSIS ---")

# Calculate sales statistics for each food item
food_statistics = sales_data.groupby("food_name")[
    "quantity_sold"
].agg(
    total_sales="sum",
    average_daily_sales="mean",
    minimum_sales="min",
    maximum_sales="max",
    standard_deviation="std"
)

# Round decimal values
food_statistics = food_statistics.round(2)

# Display the statistics
print("\n--- FOOD SALES STATISTICS ---")
print(food_statistics.to_string())

# Identify the most and least sold food items
print("\nMost sold food:",
      food_statistics["total_sales"].idxmax())

print("Least sold food:",
      food_statistics["total_sales"].idxmin())

print("\nStatistical analysis completed successfully!")

# Sales Distribution Graph
import matplotlib.pyplot as plt

# Sort food items by total sales
total_sales = food_statistics["total_sales"].sort_values(
    ascending=False
)

# Create a bar chart
plt.figure(figsize=(10, 6))

bars = plt.bar(
    total_sales.index,
    total_sales.values,
    color="#198754"
)

# Add sales values above each bar
plt.bar_label(bars, padding=3, fmt="%.0f")

# Add title and axis labels
plt.title("Total Sales by Food Item")
plt.xlabel("Food Items")
plt.ylabel("Total Portions Sold")

# Improve graph appearance
plt.ylim(0, total_sales.max() * 1.15)
plt.tight_layout()

# Display the graph
plt.show()

print("\nSales distribution graph created successfully!")

# --------------------------------------------------
# Daily Sales Trend Graph
# --------------------------------------------------

print("\n--- DAILY SALES TREND ---")

# Calculate total sales for each date
daily_sales = (
    sales_data.groupby("sale_date")["quantity_sold"]
    .sum()
    .reset_index()
    .sort_values("sale_date")
)

# Create the line graph
plt.figure(figsize=(12, 6))

plt.plot(
    daily_sales["sale_date"],
    daily_sales["quantity_sold"],
    color="#198754",
    linewidth=1
)

# Add graph title and labels
plt.title("Daily Food Sales Trend")
plt.xlabel("Date")
plt.ylabel("Total Portions Sold")

# Improve graph appearance
plt.xticks(rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()

# Display the graph
plt.show()

print("\nDaily sales trend graph created successfully!")

# --------------------------------------------------
# Weekly Sales Pattern Analysis
# --------------------------------------------------

print("\n--- WEEKLY SALES PATTERN ---")

# Create a copy of daily sales data
weekly_data = daily_sales.copy()

# Extract the day name from each date
weekly_data["day_name"] = (
    weekly_data["sale_date"].dt.day_name()
)

# Define the correct order of weekdays
day_order = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

# Calculate average sales for each weekday
weekly_sales = (
    weekly_data.groupby("day_name")["quantity_sold"]
    .mean()
    .reindex(day_order)
)

# Display average sales
print(weekly_sales.round(2))

# Identify highest and lowest demand days
print("\nHighest demand day:", weekly_sales.idxmax())
print("Lowest demand day:", weekly_sales.idxmin())

# Create the bar graph
plt.figure(figsize=(10, 6))

bars = plt.bar(
    weekly_sales.index,
    weekly_sales.values,
    color="#198754"
)

# Display values above each bar
plt.bar_label(bars, fmt="%.2f", padding=3)

# Add title and labels
plt.title("Average Food Sales by Day of the Week")
plt.xlabel("Day of the Week")
plt.ylabel("Average Portions Sold")

plt.ylim(0, weekly_sales.max() * 1.15)
plt.xticks(rotation=30)
plt.tight_layout()

# Display the graph
plt.show()

print("\nWeekly sales analysis completed successfully!")

# --------------------------------------------------
# Feature Engineering
# --------------------------------------------------

print("\n--- FEATURE ENGINEERING ---")

# Create a copy of historical sales data
model_data = sales_data.copy()

# Ensure dates are in datetime format
model_data["sale_date"] = pd.to_datetime(
    model_data["sale_date"]
)

# Extract date-based features
model_data["year"] = model_data["sale_date"].dt.year

model_data["month"] = model_data["sale_date"].dt.month

model_data["day"] = model_data["sale_date"].dt.day

model_data["day_of_week"] = (
    model_data["sale_date"].dt.day_of_week
)

# Identify weekends
model_data["is_weekend"] = (
    model_data["day_of_week"] >= 5
).astype(int)

# Calculate days since the first recorded date
model_data["day_index"] = (
    model_data["sale_date"]
    - model_data["sale_date"].min()
).dt.days

# Sort data chronologically
model_data = model_data.sort_values(
    ["sale_date", "food_name"]
).reset_index(drop=True)

# Display the prepared dataset
print("\n--- FIRST TEN RECORDS ---")

print(model_data.head(10).to_string(index=False))

# Verify dataset dimensions
print("\n--- DATASET DIMENSIONS ---")

print("Total rows:", len(model_data))
print("Total columns:", len(model_data.columns))

print("Missing values:", model_data.isnull().sum().sum())

print("\nFeature engineering completed successfully!")

# --------------------------------------------------
# Feature Selection and Encoding
# --------------------------------------------------

print("\n--- FEATURE SELECTION AND ENCODING ---")

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder

# Select input features
X = model_data[
    [
        "food_name",
        "month",
        "day_of_week",
        "day_index"
    ]
].copy()

# Select target variable
y = model_data["quantity_sold"].copy()

# Define categorical features
categorical_features = [
    "food_name",
    "month",
    "day_of_week"
]

# Define numerical features
numerical_features = [
    "day_index"
]

# Prepare the encoding process
preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),
        (
            "numerical",
            "passthrough",
            numerical_features
        )
    ]
)

# Display selected input features
print("\n--- INPUT FEATURES (X) ---")
print(X.head(10).to_string(index=False))

# Display target variable
print("\n--- TARGET VARIABLE (y) ---")
print(y.head(10).to_string(index=False))

# Verify dimensions
print("\n--- FEATURE DIMENSIONS ---")

print("X shape:", X.shape)
print("y shape:", y.shape)

print("Missing values in X:", X.isnull().sum().sum())
print("Missing values in y:", y.isnull().sum())

print("\nFeature selection completed successfully!")
print("Encoder prepared successfully!")

# --------------------------------------------------
# Training and Testing Data Split
# --------------------------------------------------

print("\n--- TRAINING AND TESTING DATA SPLIT ---")

# Get unique dates in chronological order
unique_dates = model_data["sale_date"].drop_duplicates()

# Calculate the 80% split position
split_index = int(len(unique_dates) * 0.8)

# Identify the first testing date
split_date = unique_dates.iloc[split_index]

# Create training and testing conditions
train_mask = model_data["sale_date"] < split_date
test_mask = model_data["sale_date"] >= split_date

# Split input features
X_train = X.loc[train_mask].copy()
X_test = X.loc[test_mask].copy()

# Split target variable
y_train = y.loc[train_mask].copy()
y_test = y.loc[test_mask].copy()

# Display training data dimensions
print("\n--- TRAINING DATA ---")

print("X_train shape:", X_train.shape)
print("y_train shape:", y_train.shape)

print("Start date:", model_data.loc[train_mask, "sale_date"].min())
print("End date:", model_data.loc[train_mask, "sale_date"].max())

# Display testing data dimensions
print("\n--- TESTING DATA ---")

print("X_test shape:", X_test.shape)
print("y_test shape:", y_test.shape)

print("Start date:", model_data.loc[test_mask, "sale_date"].min())
print("End date:", model_data.loc[test_mask, "sale_date"].max())

# Verify that training dates come before testing dates
assert (
    model_data.loc[train_mask, "sale_date"].max()
    < model_data.loc[test_mask, "sale_date"].min()
)

# Verify that all records are included
assert len(X_train) + len(X_test) == len(X)

print("\n--- SPLIT VERIFICATION ---")

print("Total training records:", len(X_train))
print("Total testing records:", len(X_test))

print("Total records:", len(X_train) + len(X_test))

print("\nTraining and testing data split successfully!")

# --------------------------------------------------
# Machine Learning Model Training
# --------------------------------------------------

from sklearn.linear_model import LinearRegression
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline

print("\n--- MACHINE LEARNING MODEL TRAINING ---")

# Prepare categorical and numerical features
preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            ["food_name", "month", "day_of_week"]
        ),
        (
            "numerical",
            "passthrough",
            ["day_index"]
        )
    ]
)

# Create the Linear Regression pipeline
linear_model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("regressor", LinearRegression())
    ]
)

# Train the model using training data only
linear_model.fit(X_train, y_train)

# Display training information
print("Model name: Linear Regression")
print("Training records:", len(X_train))
print("Input features:", X_train.shape[1])

print("\nLinear Regression model trained successfully!")

# --------------------------------------------------
# Machine Learning Model Evaluation
# --------------------------------------------------

import numpy as np
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

print("\n--- MACHINE LEARNING MODEL EVALUATION ---")

# Predict sales using testing data
y_pred = linear_model.predict(X_test)

# Prevent negative sales predictions
y_pred = np.maximum(y_pred, 0)

# Calculate evaluation metrics
mae = mean_absolute_error(y_test, y_pred)

rmse = np.sqrt(
    mean_squared_error(y_test, y_pred)
)

r2 = r2_score(y_test, y_pred)

# Display evaluation results
print("Model: Linear Regression")
print("Testing records:", len(X_test))

print(f"Mean Absolute Error (MAE): {mae:.2f}")
print(f"Root Mean Squared Error (RMSE): {rmse:.2f}")
print(f"R2 Score: {r2:.4f}")

# Compare actual and predicted sales
comparison = pd.DataFrame({
    "Food Name": X_test["food_name"].to_numpy(),
    "Actual Sales": y_test.to_numpy(),
    "Predicted Sales": np.round(y_pred, 2)
})

comparison["Absolute Error"] = (
    comparison["Actual Sales"] -
    comparison["Predicted Sales"]
).abs().round(2)

print("\n--- ACTUAL VS PREDICTED SALES ---")

print(comparison.head(15).to_string(index=False))

print("\nModel evaluation completed successfully!")

# --------------------------------------------------
# Baseline Model Comparison
# --------------------------------------------------

print("\n--- BASELINE MODEL COMPARISON ---")

# Calculate average sales using training data only
baseline_data = X_train.copy()

baseline_data["quantity_sold"] = y_train.to_numpy()

food_averages = baseline_data.groupby(
    "food_name"
)["quantity_sold"].mean()

# Generate baseline predictions
baseline_pred = X_test["food_name"].map(
    food_averages
)

# Handle previously unseen food items
baseline_pred = baseline_pred.fillna(
    y_train.mean()
)

# Calculate baseline evaluation metrics
baseline_mae = mean_absolute_error(
    y_test, baseline_pred
)

baseline_rmse = np.sqrt(
    mean_squared_error(y_test, baseline_pred)
)

baseline_r2 = r2_score(y_test, baseline_pred)

# Create model comparison table
model_comparison = pd.DataFrame({
    "Model": [
        "Baseline",
        "Linear Regression"
    ],
    "MAE": [
        baseline_mae,
        mae
    ],
    "RMSE": [
        baseline_rmse,
        rmse
    ],
    "R2 Score": [
        baseline_r2,
        r2
    ]
})

print("\n--- MODEL PERFORMANCE COMPARISON ---")

print(
    model_comparison.round(4).to_string(index=False)
)

# Calculate improvement in MAE
if baseline_mae > 0:
    improvement = (
        (baseline_mae - mae) / baseline_mae
    ) * 100

    print(f"\nMAE improvement: {improvement:.2f}%")

# Identify better model based on MAE
if mae < baseline_mae:
    print("Better model: Linear Regression")
elif mae > baseline_mae:
    print("Better model: Baseline")
else:
    print("Both models have equal MAE")

print("\nBaseline comparison completed successfully!")

# --------------------------------------------------
# Model Performance Visualisation
# --------------------------------------------------

print("\n--- MODEL PERFORMANCE VISUALISATION ---")

# Create scatter plot
plt.figure(figsize=(10, 6))

plt.scatter(
    y_test,
    y_pred,
    color="#198754",
    alpha=0.5,
    label="Predictions"
)

# Calculate graph limits
minimum_value = min(y_test.min(), y_pred.min())
maximum_value = max(y_test.max(), y_pred.max())

# Add perfect prediction reference line
plt.plot(
    [minimum_value, maximum_value],
    [minimum_value, maximum_value],
    color="red",
    linestyle="--",
    label="Perfect Prediction"
)

# Add graph title and labels
plt.title("Actual vs Predicted Food Sales")
plt.xlabel("Actual Portions Sold")
plt.ylabel("Predicted Portions Sold")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

# Display graph
plt.show()

print("\nModel performance graph created successfully!")

# --------------------------------------------------
# Future Food Demand Prediction
# --------------------------------------------------

print("\n--- FUTURE FOOD DEMAND PREDICTION ---")

# Find the first and last dates in the dataset
first_date = model_data["sale_date"].min()
last_date = model_data["sale_date"].max()

# Predict demand for the next day
forecast_date = last_date + pd.Timedelta(days=1)

# Get all available food items
food_items = sorted(model_data["food_name"].unique())

# Create future input data
future_data = pd.DataFrame({
    "food_name": food_items,
    "month": forecast_date.month,
    "day_of_week": forecast_date.day_of_week,
    "day_index": (forecast_date - first_date).days
})

# Generate predictions
future_predictions = linear_model.predict(future_data)

# Prevent negative predictions
future_predictions = np.maximum(future_predictions, 0)

# Round predictions to whole portions
future_predictions = np.round(
    future_predictions
).astype(int)

# Create forecast results table
forecast_results = pd.DataFrame({
    "Food Name": food_items,
    "Forecast Date": forecast_date.strftime("%Y-%m-%d"),
    "Predicted Demand": future_predictions
})

# Display forecast date
print("Forecast date:", forecast_date.strftime("%Y-%m-%d"))
print("Day:", forecast_date.day_name())

# Display forecast results
print("\n--- PREDICTED FOOD DEMAND ---")

print(forecast_results.to_string(index=False))

# Calculate total predicted demand
total_predicted_demand = future_predictions.sum()

print("\nTotal predicted portions:", total_predicted_demand)

print("\nFuture demand prediction completed successfully!")

# --------------------------------------------------
# Save the Trained Machine Learning Model
# --------------------------------------------------

import joblib
from pathlib import Path
from sklearn.base import clone

print("\n--- SAVING MACHINE LEARNING MODEL ---")

# Train the final model using all historical data
final_model = clone(linear_model)
final_model.fit(X, y)

# Create the models folder if it does not exist
models_folder = Path(__file__).resolve().parent / "models"
models_folder.mkdir(exist_ok=True)

# Store the model and important forecasting information
model_package = {
    "model": final_model,
    "first_date": first_date,
    "last_date": last_date,
    "food_items": food_items,
    "model_name": "Linear Regression",
    "mae": float(mae),
    "rmse": float(rmse),
    "r2": float(r2)
}

# Define the model file location
model_path = models_folder / "demand_forecast.joblib"

# Save the trained model
joblib.dump(model_package, model_path)

# Display confirmation
print("Model name: Linear Regression")
print("Final training records:", len(X))
print("Model file:", model_path)
print("Model saved successfully!")