import mysql.connector
from getpass import getpass

password = getpass("Enter FoodWise MySQL password: ")

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="foodwise_user",
        password=password,
        database="foodwise"
    )

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM restaurants")

    restaurants = cursor.fetchall()

    print("\nRestaurants in FoodWise:")

    for restaurant in restaurants:
        print(restaurant)

    cursor.close()
    connection.close()

except mysql.connector.Error as error:
    print("Database error:", error)