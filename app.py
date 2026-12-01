from flask import Flask, render_template, request, redirect, url_for
from flask import session, abort
from werkzeug.security import check_password_hash, generate_password_hash
import secrets
import mysql.connector
from getpass import getpass
from decimal import Decimal, InvalidOperation
from datetime import date
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from flask import send_from_directory

app = Flask(__name__)

# Flask session configuration
app.secret_key = secrets.token_hex(32)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Ask for MySQL password when starting Flask
db_password = getpass("Enter FoodWise MySQL password: ")


# Connect to the FoodWise database
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="foodwise_user",
        password=db_password,
        database="foodwise"
    )


# Homepage
@app.route("/")
def home():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT restaurant_id, restaurant_name, location FROM restaurants"
    )

    restaurants = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        restaurants=restaurants
    )


# Restaurant-specific dashboard
@app.route("/dashboard/<int:restaurant_id>")
def dashboard(restaurant_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT restaurant_name, location FROM restaurants WHERE restaurant_id = %s",
        (restaurant_id,)
    )

    restaurant = cursor.fetchone()

    cursor.close()
    connection.close()

    if restaurant is None:
        return "Restaurant not found", 404

    return render_template(
        "dashboard.html",
        restaurant_id=restaurant_id,
        restaurant_name=restaurant[0],
        restaurant_location=restaurant[1]
    )


# Restaurant-specific inventory
@app.route("/dashboard/<int:restaurant_id>/inventory")
def inventory(restaurant_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT restaurant_name FROM restaurants WHERE restaurant_id = %s",
        (restaurant_id,)
    )

    restaurant = cursor.fetchone()

    if restaurant is None:
        cursor.close()
        connection.close()
        return "Restaurant not found", 404

    cursor.execute(
        """
        SELECT inventory_id, ingredient_name, quantity, unit, expiry_date
        FROM inventory
        WHERE restaurant_id = %s
        ORDER BY ingredient_name
        """,
        (restaurant_id,)
    )

    inventory_items = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "inventory.html",
        restaurant_id=restaurant_id,
        restaurant_name=restaurant[0],
        inventory=inventory_items
    )


# Add a new ingredient
@app.route(
    "/dashboard/<int:restaurant_id>/inventory/add",
    methods=["GET", "POST"]
)
def add_ingredient(restaurant_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Check whether the restaurant exists
        cursor.execute(
            "SELECT restaurant_name FROM restaurants WHERE restaurant_id = %s",
            (restaurant_id,)
        )

        restaurant = cursor.fetchone()

        if restaurant is None:
            return "Restaurant not found", 404

        # Receive information from the HTML form
        if request.method == "POST":

            ingredient_name = request.form.get(
                "ingredient_name", ""
            ).strip()

            quantity = request.form.get("quantity", "")
            unit = request.form.get("unit", "")
            expiry_date = request.form.get("expiry_date", "")

            # Validate ingredient name
            if not ingredient_name or len(ingredient_name) > 100:
                return "Please enter a valid ingredient name.", 400

            # Validate quantity
            try:
                quantity = Decimal(quantity)

                if (
                    not quantity.is_finite()
                    or quantity < 0
                    or quantity > Decimal("99999999.99")
                    or quantity != quantity.quantize(Decimal("0.01"))
                ):
                    return "Please enter a valid quantity.", 400

            except InvalidOperation:
                return "Please enter a valid quantity.", 400

            # Validate measurement unit
            if unit not in ["kg", "g", "L", "ml", "pcs"]:
                return "Please select a valid unit.", 400

            # Validate optional expiry date
            if expiry_date:
                try:
                    expiry_date = date.fromisoformat(expiry_date)

                    if expiry_date.year < 1000:
                        return "Please enter a valid expiry date.", 400

                except ValueError:
                    return "Please enter a valid expiry date.", 400
            else:
                expiry_date = None

            # Insert the ingredient into MySQL
            cursor.execute(
                """
                INSERT INTO inventory
                (restaurant_id, ingredient_name, quantity, unit, expiry_date)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    restaurant_id,
                    ingredient_name,
                    quantity,
                    unit,
                    expiry_date
                )
            )

            connection.commit()

            # Return to the inventory page
            return redirect(
                url_for("inventory", restaurant_id=restaurant_id)
            )

        # Display the Add Ingredient form
        return render_template(
            "add_ingredient.html",
            restaurant_id=restaurant_id,
            restaurant_name=restaurant[0]
        )

    finally:
        cursor.close()
        connection.close()

# Edit an existing ingredient
@app.route(
    "/dashboard/<int:restaurant_id>/inventory/edit/<int:inventory_id>",
    methods=["GET", "POST"]
)
def edit_ingredient(restaurant_id, inventory_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Get restaurant information
        cursor.execute(
            "SELECT restaurant_name FROM restaurants WHERE restaurant_id = %s",
            (restaurant_id,)
        )

        restaurant = cursor.fetchone()

        if restaurant is None:
            return "Restaurant not found", 404

        # Get existing ingredient information
        cursor.execute(
            """
            SELECT inventory_id, ingredient_name, quantity, unit, expiry_date
            FROM inventory
            WHERE inventory_id = %s AND restaurant_id = %s
            """,
            (inventory_id, restaurant_id)
        )

        ingredient = cursor.fetchone()

        if ingredient is None:
            return "Ingredient not found", 404

        # Receive updated information from the form
        if request.method == "POST":

            ingredient_name = request.form.get(
                "ingredient_name", ""
            ).strip()

            quantity = request.form.get("quantity", "")
            unit = request.form.get("unit", "")
            expiry_date = request.form.get("expiry_date", "")

            # Validate ingredient name
            if not ingredient_name or len(ingredient_name) > 100:
                return "Please enter a valid ingredient name.", 400

            # Validate quantity
            try:
                quantity = Decimal(quantity)

                if (
                    not quantity.is_finite()
                    or quantity < 0
                    or quantity > Decimal("99999999.99")
                    or quantity != quantity.quantize(Decimal("0.01"))
                ):
                    return "Please enter a valid quantity.", 400

            except InvalidOperation:
                return "Please enter a valid quantity.", 400

            # Validate measurement unit
            if unit not in ["kg", "g", "L", "ml", "pcs"]:
                return "Please select a valid unit.", 400

            # Validate optional expiry date
            if expiry_date:
                try:
                    expiry_date = date.fromisoformat(expiry_date)

                    if expiry_date.year < 1000:
                        return "Please enter a valid expiry date.", 400

                except ValueError:
                    return "Please enter a valid expiry date.", 400
            else:
                expiry_date = None

            # Update ingredient information in MySQL
            cursor.execute(
                """
                UPDATE inventory
                SET ingredient_name = %s,
                    quantity = %s,
                    unit = %s,
                    expiry_date = %s
                WHERE inventory_id = %s AND restaurant_id = %s
                """,
                (
                    ingredient_name,
                    quantity,
                    unit,
                    expiry_date,
                    inventory_id,
                    restaurant_id
                )
            )

            connection.commit()

            # Return to the inventory page
            return redirect(
                url_for("inventory", restaurant_id=restaurant_id)
            )

        # Display the Edit Ingredient form
        return render_template(
            "edit_ingredient.html",
            restaurant_id=restaurant_id,
            restaurant_name=restaurant[0],
            ingredient=ingredient
        )

    finally:
        cursor.close()
        connection.close()


# Delete an existing ingredient
@app.route(
    "/dashboard/<int:restaurant_id>/inventory/delete/<int:inventory_id>",
    methods=["POST"]
)
def delete_ingredient(restaurant_id, inventory_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Delete the selected ingredient
        cursor.execute(
            """
            DELETE FROM inventory
            WHERE inventory_id = %s AND restaurant_id = %s
            """,
            (inventory_id, restaurant_id)
        )

        # Check whether the ingredient exists
        if cursor.rowcount == 0:
            return "Ingredient not found", 404

        # Save changes to the database
        connection.commit()

        # Return to the inventory page
        return redirect(
            url_for("inventory", restaurant_id=restaurant_id)
        )

    finally:
        cursor.close()
        connection.close()


# Restaurant-specific Food Waste Management
@app.route("/dashboard/<int:restaurant_id>/food-waste")
def food_waste(restaurant_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Get restaurant information
        cursor.execute(
            "SELECT restaurant_name FROM restaurants WHERE restaurant_id = %s",
            (restaurant_id,)
        )

        restaurant = cursor.fetchone()

        if restaurant is None:
            return "Restaurant not found", 404

        # Get food waste records for the selected restaurant
        cursor.execute(
            """
            SELECT waste_id, food_name, quantity, unit, reason, waste_date
            FROM food_waste
            WHERE restaurant_id = %s
            ORDER BY waste_date DESC, waste_id DESC
            """,
            (restaurant_id,)
        )

        waste_records = cursor.fetchall()

        # Display the Food Waste Management page
        return render_template(
            "food_waste.html",
            restaurant_id=restaurant_id,
            restaurant_name=restaurant[0],
            waste_records=waste_records
        )

    finally:
        cursor.close()
        connection.close()


# Add a new food waste record
@app.route(
    "/dashboard/<int:restaurant_id>/food-waste/add",
    methods=["GET", "POST"]
)
def add_food_waste(restaurant_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Get restaurant information
        cursor.execute(
            "SELECT restaurant_name FROM restaurants WHERE restaurant_id = %s",
            (restaurant_id,)
        )

        restaurant = cursor.fetchone()

        if restaurant is None:
            return "Restaurant not found", 404

        if request.method == "POST":

            # Get information from the form
            food_name = request.form.get("food_name", "").strip()
            quantity = request.form.get("quantity", "")
            unit = request.form.get("unit", "")
            reason = request.form.get("reason", "")
            waste_date = request.form.get("waste_date", "")

            # Validate food name
            if not food_name or len(food_name) > 100:
                return "Please enter a valid food name.", 400

            # Validate quantity
            try:
                quantity = Decimal(quantity)

                if (
                    not quantity.is_finite()
                    or quantity <= 0
                    or quantity > Decimal("99999999.99")
                    or quantity != quantity.quantize(Decimal("0.01"))
                ):
                    return "Please enter a valid quantity.", 400

            except InvalidOperation:
                return "Please enter a valid quantity.", 400

            # Validate measurement unit
            if unit not in ["kg", "g", "L", "ml", "pcs"]:
                return "Please select a valid unit.", 400

            # Validate reason for waste
            valid_reasons = [
                "Expired Food",
                "Spoilage",
                "Overproduction",
                "Customer Leftovers",
                "Preparation Waste",
                "Incorrect Order",
                "Other"
            ]

            if reason not in valid_reasons:
                return "Please select a valid reason.", 400

            # Validate waste date
            try:
                waste_date = date.fromisoformat(waste_date)

                if waste_date.year < 1000 or waste_date > date.today():
                    return "Please enter a valid waste date.", 400

            except ValueError:
                return "Please enter a valid waste date.", 400

            # Insert food waste record into MySQL
            cursor.execute(
                """
                INSERT INTO food_waste
                (restaurant_id, food_name, quantity, unit, reason, waste_date)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    restaurant_id,
                    food_name,
                    quantity,
                    unit,
                    reason,
                    waste_date
                )
            )

            connection.commit()

            # Return to Food Waste Management
            return redirect(
                url_for("food_waste", restaurant_id=restaurant_id)
            )

        # Display the Add Food Waste form
        return render_template(
            "add_food_waste.html",
            restaurant_id=restaurant_id,
            restaurant_name=restaurant[0]
        )

    finally:
        cursor.close()
        connection.close()


# Edit an existing food waste record
@app.route(
    "/dashboard/<int:restaurant_id>/food-waste/edit/<int:waste_id>",
    methods=["GET", "POST"]
)
def edit_food_waste(restaurant_id, waste_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Get restaurant information
        cursor.execute(
            "SELECT restaurant_name FROM restaurants WHERE restaurant_id = %s",
            (restaurant_id,)
        )

        restaurant = cursor.fetchone()

        if restaurant is None:
            return "Restaurant not found", 404

        # Get the selected food waste record
        cursor.execute(
            """
            SELECT waste_id, food_name, quantity, unit, reason, waste_date
            FROM food_waste
            WHERE waste_id = %s AND restaurant_id = %s
            """,
            (waste_id, restaurant_id)
        )

        waste_record = cursor.fetchone()

        if waste_record is None:
            return "Food waste record not found", 404

        if request.method == "POST":

            # Get updated information from the form
            food_name = request.form.get("food_name", "").strip()
            quantity = request.form.get("quantity", "")
            unit = request.form.get("unit", "")
            reason = request.form.get("reason", "")
            waste_date = request.form.get("waste_date", "")

            # Validate food name
            if not food_name or len(food_name) > 100:
                return "Please enter a valid food name.", 400

            # Validate quantity
            try:
                quantity = Decimal(quantity)

                if (
                    not quantity.is_finite()
                    or quantity <= 0
                    or quantity > Decimal("99999999.99")
                    or quantity != quantity.quantize(Decimal("0.01"))
                ):
                    return "Please enter a valid quantity.", 400

            except InvalidOperation:
                return "Please enter a valid quantity.", 400

            # Validate measurement unit
            if unit not in ["kg", "g", "L", "ml", "pcs"]:
                return "Please select a valid unit.", 400

            # Validate reason for waste
            valid_reasons = [
                "Expired Food",
                "Spoilage",
                "Overproduction",
                "Customer Leftovers",
                "Preparation Waste",
                "Incorrect Order",
                "Other"
            ]

            if reason not in valid_reasons:
                return "Please select a valid reason.", 400

            # Validate waste date
            try:
                waste_date = date.fromisoformat(waste_date)

                if waste_date.year < 1000 or waste_date > date.today():
                    return "Please enter a valid waste date.", 400

            except ValueError:
                return "Please enter a valid waste date.", 400

            # Update the existing food waste record
            cursor.execute(
                """
                UPDATE food_waste
                SET food_name = %s,
                    quantity = %s,
                    unit = %s,
                    reason = %s,
                    waste_date = %s
                WHERE waste_id = %s AND restaurant_id = %s
                """,
                (
                    food_name,
                    quantity,
                    unit,
                    reason,
                    waste_date,
                    waste_id,
                    restaurant_id
                )
            )

            connection.commit()

            # Return to Food Waste Management
            return redirect(
                url_for("food_waste", restaurant_id=restaurant_id)
            )

        # Display the Edit Food Waste form
        return render_template(
            "edit_food_waste.html",
            restaurant_id=restaurant_id,
            restaurant_name=restaurant[0],
            waste_record=waste_record
        )

    finally:
        cursor.close()
        connection.close()


# Delete an existing food waste record
@app.route(
    "/dashboard/<int:restaurant_id>/food-waste/delete/<int:waste_id>",
    methods=["POST"]
)
def delete_food_waste(restaurant_id, waste_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Delete the selected food waste record
        cursor.execute(
            """
            DELETE FROM food_waste
            WHERE waste_id = %s AND restaurant_id = %s
            """,
            (waste_id, restaurant_id)
        )

        if cursor.rowcount == 0:
            return "Food waste record not found", 404

        # Save changes to the database
        connection.commit()

        # Return to Food Waste Management
        return redirect(
            url_for("food_waste", restaurant_id=restaurant_id)
        )

    finally:
        cursor.close()
        connection.close()


# Restaurant-specific Sales Management
@app.route("/dashboard/<int:restaurant_id>/sales")
def sales(restaurant_id):

    # Pagination settings
    page = request.args.get("page", 1, type=int)
    page = max(1, page)
    per_page = 25

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Get restaurant information
        cursor.execute(
            """
            SELECT restaurant_name
            FROM restaurants
            WHERE restaurant_id = %s
            """,
            (restaurant_id,)
        )

        restaurant = cursor.fetchone()

        if restaurant is None:
            return "Restaurant not found", 404

        # Calculate sales summary
        cursor.execute(
            """
            SELECT
                COUNT(*),
                COALESCE(SUM(quantity_sold), 0),
                COALESCE(SUM(quantity_sold * unit_price), 0)
            FROM sales
            WHERE restaurant_id = %s
            """,
            (restaurant_id,)
        )

        sales_summary = cursor.fetchone()

        total_records = sales_summary[0]
        total_portions = sales_summary[1]
        total_revenue = sales_summary[2]

        # Calculate total number of pages
        total_pages = max(
            1,
            (total_records + per_page - 1) // per_page
        )

        # Prevent invalid page numbers
        page = min(page, total_pages)

        # Calculate starting position
        offset = (page - 1) * per_page

        # Retrieve sales records for the current page
        cursor.execute(
            """
            SELECT sale_id, food_name, quantity_sold,
                   unit_price, sale_date,
                   data_source, price_source
            FROM sales
            WHERE restaurant_id = %s
            ORDER BY sale_date DESC, sale_id DESC
            LIMIT %s OFFSET %s
            """,
            (restaurant_id, per_page, offset)
        )

        sales_records = cursor.fetchall()

        # Calculate displayed record range
        start_record = offset + 1 if total_records > 0 else 0
        end_record = offset + len(sales_records)

        return render_template(
            "sales.html",
            restaurant_id=restaurant_id,
            restaurant_name=restaurant[0],
            sales_records=sales_records,
            total_records=total_records,
            total_portions=total_portions,
            total_revenue=total_revenue,
            page=page,
            per_page=per_page,
            total_pages=total_pages,
            start_record=start_record,
            end_record=end_record
        )

    finally:
        cursor.close()
        connection.close()


# Add a new sales record
@app.route(
    "/dashboard/<int:restaurant_id>/sales/add",
    methods=["GET", "POST"]
)
def add_sale(restaurant_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            "SELECT restaurant_name FROM restaurants WHERE restaurant_id = %s",
            (restaurant_id,)
        )

        restaurant = cursor.fetchone()

        if restaurant is None:
            return "Restaurant not found", 404

        if request.method == "POST":

            food_name = request.form.get("food_name", "").strip()
            quantity_sold = request.form.get("quantity_sold", "")
            unit_price = request.form.get("unit_price", "")
            sale_date = request.form.get("sale_date", "")

            # Validate food name
            if not food_name or len(food_name) > 100:
                return "Please enter a valid food name.", 400

            # Validate quantity sold
            try:
                quantity_sold = int(quantity_sold)

                if quantity_sold <= 0 or quantity_sold > 2147483647:
                    return "Please enter a valid quantity.", 400

            except ValueError:
                return "Please enter a valid quantity.", 400

            # Validate unit price
            try:
                unit_price = Decimal(unit_price)

                if (
                    not unit_price.is_finite()
                    or unit_price < 0
                    or unit_price > Decimal("99999999.99")
                    or unit_price != unit_price.quantize(Decimal("0.01"))
                ):
                    return "Please enter a valid unit price.", 400

            except InvalidOperation:
                return "Please enter a valid unit price.", 400

            # Validate sale date
            try:
                sale_date = date.fromisoformat(sale_date)

                if sale_date.year < 1000 or sale_date > date.today():
                    return "Please enter a valid sale date.", 400

            except ValueError:
                return "Please enter a valid sale date.", 400

            # Insert sales record into MySQL
            cursor.execute(
                """
                INSERT INTO sales
                (restaurant_id, food_name, quantity_sold,
                 unit_price, sale_date)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    restaurant_id,
                    food_name,
                    quantity_sold,
                    unit_price,
                    sale_date
                )
            )

            connection.commit()

            return redirect(
                url_for("sales", restaurant_id=restaurant_id)
            )

        return render_template(
            "add_sale.html",
            restaurant_id=restaurant_id,
            restaurant_name=restaurant[0]
        )

    finally:

        cursor.close()
        connection.close()


# Edit an existing sales record
@app.route(
    "/dashboard/<int:restaurant_id>/sales/edit/<int:sale_id>",
    methods=["GET", "POST"]
)
def edit_sale(restaurant_id, sale_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        # Retrieve restaurant information
        cursor.execute(
            "SELECT restaurant_name FROM restaurants WHERE restaurant_id = %s",
            (restaurant_id,)
        )

        restaurant = cursor.fetchone()

        if restaurant is None:
            return "Restaurant not found", 404

        # Retrieve the existing sales record
        cursor.execute(
            """
            SELECT sale_id, food_name, quantity_sold,
                   unit_price, sale_date
            FROM sales
            WHERE sale_id = %s AND restaurant_id = %s
            """,
            (sale_id, restaurant_id)
        )

        sale_record = cursor.fetchone()

        if sale_record is None:
            return "Sales record not found", 404

        if request.method == "POST":

            food_name = request.form.get("food_name", "").strip()
            quantity_sold = request.form.get("quantity_sold", "")
            unit_price = request.form.get("unit_price", "")
            sale_date = request.form.get("sale_date", "")

            # Validate food name
            if not food_name or len(food_name) > 100:
                return "Please enter a valid food name.", 400

            # Validate quantity sold
            try:
                quantity_sold = int(quantity_sold)

                if quantity_sold <= 0 or quantity_sold > 2147483647:
                    return "Please enter a valid quantity.", 400

            except ValueError:
                return "Please enter a valid quantity.", 400

            # Validate unit price
            try:
                unit_price = Decimal(unit_price)

                if (
                    not unit_price.is_finite()
                    or unit_price < 0
                    or unit_price > Decimal("99999999.99")
                    or unit_price != unit_price.quantize(Decimal("0.01"))
                ):
                    return "Please enter a valid unit price.", 400

            except InvalidOperation:
                return "Please enter a valid unit price.", 400

            # Validate sale date
            try:
                sale_date = date.fromisoformat(sale_date)

                if sale_date.year < 1000 or sale_date > date.today():
                    return "Please enter a valid sale date.", 400

            except ValueError:
                return "Please enter a valid sale date.", 400

            # Update the sales record in MySQL
            cursor.execute(
                """
                UPDATE sales
                SET food_name = %s,
                    quantity_sold = %s,
                    unit_price = %s,
                    sale_date = %s
                WHERE sale_id = %s AND restaurant_id = %s
                """,
                (
                    food_name,
                    quantity_sold,
                    unit_price,
                    sale_date,
                    sale_id,
                    restaurant_id
                )
            )

            connection.commit()

            return redirect(
                url_for("sales", restaurant_id=restaurant_id)
            )

        return render_template(
            "edit_sale.html",
            restaurant_id=restaurant_id,
            restaurant_name=restaurant[0],
            sale_record=sale_record
        )

    finally:

        cursor.close()
        connection.close()


 # Delete an existing sales record
@app.route(
    "/dashboard/<int:restaurant_id>/sales/delete/<int:sale_id>",
    methods=["POST"]
)
def delete_sale(restaurant_id, sale_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        # Delete the selected sales record
        cursor.execute(
            """
            DELETE FROM sales
            WHERE sale_id = %s AND restaurant_id = %s
            """,
            (sale_id, restaurant_id)
        )

        # Check whether the record exists
        if cursor.rowcount == 0:
            return "Sales record not found", 404

        # Save the changes
        connection.commit()

        # Return to Sales Management
        return redirect(
            url_for("sales", restaurant_id=restaurant_id)
        )

    finally:

        cursor.close()
        connection.close()  


# Restaurant-specific Demand Forecasting
@app.route("/dashboard/<int:restaurant_id>/forecast")
def demand_forecast(restaurant_id):

    # Connect to the database
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT restaurant_name
            FROM restaurants
            WHERE restaurant_id = %s
            """,
            (restaurant_id,)
        )

        restaurant = cursor.fetchone()

    finally:
        cursor.close()
        connection.close()

    # Check whether the restaurant exists
    if restaurant is None:
        return "Restaurant not found", 404

    restaurant_name = restaurant[0]

    # Restrict the historical model to the demo restaurant
    if restaurant_id != 2:
        return "Forecasting is currently available only for the Mendeley Demo Restaurant.", 403

    # Locate the saved machine learning model
    model_path = (
        Path(__file__).resolve().parent
        / "models"
        / "demand_forecast.joblib"
    )

    # Check whether the model exists
    if not model_path.exists():
        return "Forecasting model not found.", 503

    # Load the saved model package
    model_package = joblib.load(model_path)

    model = model_package["model"]
    food_items = model_package["food_items"]

    first_date = pd.Timestamp(model_package["first_date"])
    last_date = pd.Timestamp(model_package["last_date"])

    # Predict the next day after the historical dataset
    forecast_date = last_date + pd.Timedelta(days=1)

    # Prepare the input features
    future_data = pd.DataFrame({
        "food_name": food_items,
        "month": forecast_date.month,
        "day_of_week": forecast_date.day_of_week,
        "day_index": (forecast_date - first_date).days
    })

    # Generate demand predictions
    predictions = model.predict(future_data)

    # Convert predictions into non-negative whole portions
    predictions = np.maximum(
        0, np.round(predictions)
    ).astype(int)

    # Prepare forecast results
    forecast_results = []

    for food, prediction in zip(food_items, predictions):
        forecast_results.append({
            "food_name": food,
            "predicted_demand": int(prediction)
        })

    # Calculate total predicted demand
    total_predicted = int(predictions.sum())

    # Display the demand forecasting webpage
    return render_template(
        "forecast.html",
        restaurant_id=restaurant_id,
        restaurant_name=restaurant_name,
        forecast_date=forecast_date.strftime("%d %b %Y"),
        forecast_day=forecast_date.day_name(),
        model_name=model_package["model_name"],
        mae=model_package["mae"],
        rmse=model_package["rmse"],
        r2=model_package["r2"],
        total_predicted=total_predicted,
        forecast_results=forecast_results
    )

# Restaurant-specific Analytics and Reporting
@app.route("/dashboard/<int:restaurant_id>/analytics")
def analytics(restaurant_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        # Retrieve restaurant information
        cursor.execute(
            """
            SELECT restaurant_name
            FROM restaurants
            WHERE restaurant_id = %s
            """,
            (restaurant_id,)
        )

        restaurant = cursor.fetchone()

        if restaurant is None:
            return "Restaurant not found", 404

        # Calculate sales summary
        cursor.execute(
            """
            SELECT
                COUNT(*),
                COALESCE(SUM(quantity_sold), 0),
                COALESCE(SUM(quantity_sold * unit_price), 0)
            FROM sales
            WHERE restaurant_id = %s
            """,
            (restaurant_id,)
        )

        sales_summary = cursor.fetchone()

        total_sales_records = sales_summary[0]
        total_portions = sales_summary[1]
        total_revenue = sales_summary[2]

        # Find the best-selling food
        cursor.execute(
            """
            SELECT food_name, SUM(quantity_sold) AS total_sold
            FROM sales
            WHERE restaurant_id = %s
            GROUP BY food_name
            ORDER BY total_sold DESC, food_name ASC
            LIMIT 1
            """,
            (restaurant_id,)
        )

        best_selling_food = cursor.fetchone()

        # Count food waste records
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM food_waste
            WHERE restaurant_id = %s
            """,
            (restaurant_id,)
        )

        total_waste_records = cursor.fetchone()[0]

        # Calculate food waste separately by unit
        cursor.execute(
            """
            SELECT unit, SUM(quantity)
            FROM food_waste
            WHERE restaurant_id = %s
            GROUP BY unit
            ORDER BY unit
            """,
            (restaurant_id,)
        )

        waste_summary = cursor.fetchall()

        # Count inventory items
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM inventory
            WHERE restaurant_id = %s
            """,
            (restaurant_id,)
        )

        total_inventory_items = cursor.fetchone()[0]

        # Count expired inventory items
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM inventory
            WHERE restaurant_id = %s
            AND expiry_date < CURDATE()
            """,
            (restaurant_id,)
        )

        expired_items = cursor.fetchone()[0]

        # Count items expiring within seven days
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM inventory
            WHERE restaurant_id = %s
            AND expiry_date BETWEEN CURDATE()
            AND DATE_ADD(CURDATE(), INTERVAL 7 DAY)
            """,
            (restaurant_id,)
        )

        expiring_items = cursor.fetchone()[0]

        # ----------------------------------------
        # CHART 1: Sales by Food Item
        # ----------------------------------------

        cursor.execute(
            """
            SELECT food_name, SUM(quantity_sold)
            FROM sales
            WHERE restaurant_id = %s
            GROUP BY food_name
            ORDER BY SUM(quantity_sold) DESC
            """,
            (restaurant_id,)
        )

        food_sales_data = cursor.fetchall()

        food_sales_labels = [
            row[0] for row in food_sales_data
        ]

        food_sales_values = [
            int(row[1]) for row in food_sales_data
        ]

        # ----------------------------------------
        # CHART 2: Monthly Sales Trend
        # ----------------------------------------

        cursor.execute(
            """
            SELECT
                DATE_FORMAT(sale_date, '%Y-%m') AS sale_month,
                SUM(quantity_sold)
            FROM sales
            WHERE restaurant_id = %s
            GROUP BY sale_month
            ORDER BY sale_month
            """,
            (restaurant_id,)
        )

        monthly_sales_data = cursor.fetchall()

        monthly_sales_labels = [
            row[0] for row in monthly_sales_data
        ]

        monthly_sales_values = [
            int(row[1]) for row in monthly_sales_data
        ]

        # ----------------------------------------
        # CHART 3: Monthly Revenue Trend
        # ----------------------------------------

        cursor.execute(
            """
            SELECT
                DATE_FORMAT(sale_date, '%Y-%m') AS sale_month,
                SUM(quantity_sold * unit_price)
            FROM sales
            WHERE restaurant_id = %s
            GROUP BY sale_month
            ORDER BY sale_month
            """,
            (restaurant_id,)
        )

        monthly_revenue_data = cursor.fetchall()

        monthly_revenue_labels = [
            row[0] for row in monthly_revenue_data
        ]

        monthly_revenue_values = [
            float(row[1]) for row in monthly_revenue_data
        ]

        # ----------------------------------------
        # CHART 4: Food Waste by Reason
        # ----------------------------------------

        cursor.execute(
            """
            SELECT reason, COUNT(*)
            FROM food_waste
            WHERE restaurant_id = %s
            GROUP BY reason
            ORDER BY COUNT(*) DESC
            """,
            (restaurant_id,)
        )

        waste_reason_data = cursor.fetchall()

        waste_reason_labels = [
            row[0] for row in waste_reason_data
        ]

        waste_reason_values = [
            int(row[1]) for row in waste_reason_data
        ]

        # ----------------------------------------
        # CHART 5: Inventory Expiry Status
        # ----------------------------------------

        other_inventory_items = (
            total_inventory_items
            - expired_items
            - expiring_items
        )

        inventory_status_labels = [
            "Expired",
            "Expiring Within 7 Days",
            "Other / No Expiry Date"
        ]

        inventory_status_values = [
            int(expired_items),
            int(expiring_items),
            int(other_inventory_items)
        ]

        # Send analytics data to the HTML page
        return render_template(
            "analytics.html",
            restaurant_id=restaurant_id,
            restaurant_name=restaurant[0],

            total_sales_records=total_sales_records,
            total_portions=total_portions,
            total_revenue=total_revenue,
            best_selling_food=best_selling_food,

            total_waste_records=total_waste_records,
            waste_summary=waste_summary,

            total_inventory_items=total_inventory_items,
            expired_items=expired_items,
            expiring_items=expiring_items,

            food_sales_labels=food_sales_labels,
            food_sales_values=food_sales_values,

            monthly_sales_labels=monthly_sales_labels,
            monthly_sales_values=monthly_sales_values,

            monthly_revenue_labels=monthly_revenue_labels,
            monthly_revenue_values=monthly_revenue_values,

            waste_reason_labels=waste_reason_labels,
            waste_reason_values=waste_reason_values,

            inventory_status_labels=inventory_status_labels,
            inventory_status_values=inventory_status_values
        )

    finally:
        cursor.close()
        connection.close()
# ========================================
# LOGIN PAGE
# ========================================


@app.route("/login", methods=["GET", "POST"])
def login():

    error = None

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        try:

            cursor.execute(
                """
                SELECT user_id, full_name, email,
                       password_hash, role, restaurant_id
                FROM users
                WHERE email = %s
                """,
                (email,)
            )

            user = cursor.fetchone()

            if user and check_password_hash(
                user["password_hash"], password
            ):

                # Clear any previous session
                session.clear()

                # Store logged-in user information
                session["user_id"] = user["user_id"]
                session["full_name"] = user["full_name"]
                session["role"] = user["role"]
                session["restaurant_id"] = user["restaurant_id"]

                # Redirect administrator
                if user["role"] == "admin":
                    return redirect(url_for("home"))

                # Redirect restaurant manager
                return redirect(
                    url_for(
                        "dashboard",
                        restaurant_id=user["restaurant_id"]
                    )
                )

            else:

                error = "Invalid email address or password."

        finally:

            cursor.close()
            connection.close()

    return render_template("login.html", error=error)



# ========================================
# CENTRALISED ROUTE PROTECTION
# ========================================

@app.before_request
def require_login():

    # Allow access to public pages and static files
    if request.endpoint in (
    "login",
    "static",
    "service_worker"
):
        return None
    # Check whether the user is logged in
    if "user_id" not in session:
        return redirect(url_for("login"))

    # Verify the current user in MySQL
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT user_id, full_name, role, restaurant_id
            FROM users
            WHERE user_id = %s
            """,
            (session["user_id"],)
        )

        user = cursor.fetchone()

    finally:

        cursor.close()
        connection.close()

    # Remove invalid sessions
    if user is None:

        session.clear()

        return redirect(url_for("login"))

    # Update session with current account details
    session["full_name"] = user["full_name"]
    session["role"] = user["role"]
    session["restaurant_id"] = user["restaurant_id"]

    # Reject invalid roles
    if user["role"] not in ("admin", "manager"):

        session.clear()

        return redirect(url_for("login"))

    # Administrator-only pages
    admin_only_pages = ("register",)

    if request.endpoint in admin_only_pages:

        if user["role"] != "admin":
            abort(403)

    # Restaurant manager restrictions
    if user["role"] == "manager":

        assigned_restaurant = user["restaurant_id"]

        if assigned_restaurant is None:

            session.clear()

            return redirect(url_for("login"))

        # Redirect managers to their assigned dashboard
        if request.endpoint == "home":

            return redirect(
                url_for(
                    "dashboard",
                    restaurant_id=assigned_restaurant
                )
            )

        # Check restaurant access permissions
        restaurant_id = (
            request.view_args or {}
        ).get("restaurant_id")

        if restaurant_id is not None:

            if restaurant_id != assigned_restaurant:
                abort(403)

    return None


# ========================================
# LOGOUT FUNCTIONALITY
# ========================================

@app.route("/logout", methods=["POST"])
def logout():

    token = session.get("logout_token", "")
    submitted_token = request.form.get("logout_token", "")

    if not token or not secrets.compare_digest(
        token, submitted_token
    ):
        abort(403)

    session.clear()

    return redirect(url_for("login"))


@app.context_processor
def inject_logout_token():

    if "user_id" in session:

        if "logout_token" not in session:
            session["logout_token"] = secrets.token_hex(32)

    return {
        "logout_token": session.get("logout_token", "")
    }



# ========================================
# USER REGISTRATION
# ========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    # Only administrators can create accounts
    if session.get("role") != "admin":
        abort(403)

    error = None
    success = None

    # Generate registration security token
    if "register_token" not in session:
        session["register_token"] = secrets.token_hex(32)

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        # Get available restaurants
        cursor.execute(
            """
            SELECT restaurant_id, restaurant_name
            FROM restaurants
            ORDER BY restaurant_name
            """
        )

        restaurants = cursor.fetchall()

        if request.method == "POST":

            # Validate security token
            submitted_token = request.form.get(
                "csrf_token", ""
            )

            if not secrets.compare_digest(
                session["register_token"],
                submitted_token
            ):
                abort(403)

            # Get form details
            full_name = request.form.get(
                "full_name", ""
            ).strip()

            email = request.form.get(
                "email", ""
            ).strip().lower()

            password = request.form.get(
                "password", ""
            )

            confirm_password = request.form.get(
                "confirm_password", ""
            )

            restaurant_id = request.form.get(
                "restaurant_id", ""
            )

            # Validate restaurant ID
            try:
                restaurant_id = int(restaurant_id)
            except ValueError:
                restaurant_id = None

            valid_restaurant_ids = [
                restaurant[0] for restaurant in restaurants
            ]

            # Validate registration details
            if not full_name or len(full_name) > 100:

                error = "Please enter a valid full name."

            elif (
                len(email) > 255
                or email.count("@") != 1
                or not all(email.split("@"))
                or any(char.isspace() for char in email)
            ):

                error = "Please enter a valid email address."

            elif len(password) < 12:

                error = "Password must contain at least 12 characters."

            elif len(password) > 128:

                error = "Password must not exceed 128 characters."

            elif password != confirm_password:

                error = "Passwords do not match."

            elif restaurant_id not in valid_restaurant_ids:

                error = "Please select a valid restaurant."

            else:

                # Check for an existing email
                cursor.execute(
                    """
                    SELECT user_id
                    FROM users
                    WHERE email = %s
                    """,
                    (email,)
                )

                existing_user = cursor.fetchone()

                if existing_user:

                    error = "An account with this email already exists."

                else:

                    # Hash the password
                    password_hash = generate_password_hash(
                        password
                    )

                    # Create restaurant manager account
                    cursor.execute(
                        """
                        INSERT INTO users
                        (
                            full_name,
                            email,
                            password_hash,
                            role,
                            restaurant_id
                        )
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            full_name,
                            email,
                            password_hash,
                            "manager",
                            restaurant_id
                        )
                    )

                    connection.commit()

                    success = (
                        "Restaurant manager account "
                        "created successfully!"
                    )

                    # Generate a new security token
                    session["register_token"] = secrets.token_hex(32)

    except mysql.connector.Error as db_error:

        connection.rollback()

        if db_error.errno == 1062:
            error = "An account with this email already exists."
        else:
            app.logger.exception("Registration database error")
            error = "Unable to create the account. Please try again."

        restaurants = locals().get("restaurants", [])

    finally:

        cursor.close()
        connection.close()

    return render_template(
        "register.html",
        restaurants=restaurants,
        error=error,
        success=success,
        csrf_token=session["register_token"]
    )

# ========================================
# CUSTOM ACCESS DENIED PAGE
# ========================================

@app.errorhandler(403)
def access_denied(error):

    return render_template("403.html"), 403



# ========================================
# PWA SERVICE WORKER
# ========================================

@app.route("/service-worker.js")
def service_worker():

    return send_from_directory(
        app.static_folder,
        "service-worker.js",
        mimetype="application/javascript"
    )


# Run the Flask application
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)

