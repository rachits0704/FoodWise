
import mysql.connector
from getpass import getpass
from werkzeug.security import generate_password_hash


def create_admin():

    print("\nFoodWise - Create Administrator Account")
    print("----------------------------------------")

    full_name = input("Enter full name: ").strip()
    email = input("Enter email address: ").strip().lower()

    password = getpass("Enter password: ")
    confirm_password = getpass("Confirm password: ")

    # Validate user details
    if not full_name or len(full_name) > 100:
        print("Please enter a valid full name.")
        return

    if "@" not in email or len(email) > 255:
        print("Please enter a valid email address.")
        return

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    # Generate secure password hash
    password_hash = generate_password_hash(password)

    # Enter MySQL password
    db_password = getpass("Enter FoodWise MySQL password: ")

    connection = None
    cursor = None

    try:

        connection = mysql.connector.connect(
            host="localhost",
            user="foodwise_user",
            password=db_password,
            database="foodwise"
        )

        cursor = connection.cursor()

        # Check whether the email already exists
        cursor.execute(
            "SELECT user_id FROM users WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():
            print("An account with this email already exists.")
            return

        # Insert administrator account
        cursor.execute(
            """
            INSERT INTO users
            (full_name, email, password_hash, role, restaurant_id)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (full_name, email, password_hash, "admin", None)
        )

        connection.commit()

        print("\nAdministrator account created successfully!")
        print("Name:", full_name)
        print("Email:", email)
        print("Role: Administrator")

    except mysql.connector.Error as error:

        print("Database error:", error)

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    create_admin()
