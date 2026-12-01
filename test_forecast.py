import joblib
import pandas as pd
import numpy as np
from pathlib import Path

print("\n--- SAVED MODEL TESTING ---")

# Locate the saved model
model_path = (
    Path(__file__).resolve().parent
    / "models"
    / "demand_forecast.joblib"
)

# Load the saved model package
model_package = joblib.load(model_path)

# Extract the saved information
model = model_package["model"]
first_date = model_package["first_date"]
last_date = model_package["last_date"]
food_items = model_package["food_items"]

print("Model loaded successfully!")
print("Model name:", model_package["model_name"])

# Display model evaluation results
print("\n--- MODEL PERFORMANCE ---")

print("MAE:", round(model_package["mae"], 2))
print("RMSE:", round(model_package["rmse"], 2))
print("R2 Score:", round(model_package["r2"], 4))

# Select the next historical forecast date
forecast_date = last_date + pd.Timedelta(days=1)

# Prepare prediction input
future_data = pd.DataFrame({
    "food_name": food_items,
    "month": forecast_date.month,
    "day_of_week": forecast_date.day_of_week,
    "day_index": (forecast_date - first_date).days
})

# Generate predictions using the saved model
predictions = model.predict(future_data)

# Check that predictions are valid numbers
assert np.isfinite(predictions).all()

# Convert predictions into whole portions
predictions = np.maximum(predictions, 0)
predictions = np.round(predictions).astype(int)

# Create results table
results = pd.DataFrame({
    "Food Name": food_items,
    "Predicted Demand": predictions
})

# Display prediction results
print("\n--- FORECAST RESULTS ---")

print("Forecast date:", forecast_date.strftime("%Y-%m-%d"))
print("Day:", forecast_date.day_name())

print(results.to_string(index=False))

print("\nTotal predicted portions:", predictions.sum())

# Verify predictions
assert len(predictions) == len(food_items)
assert (predictions >= 0).all()

print("\nAll saved model tests passed successfully!")