import mysql.connector
from mysql.connector import Error
import os

test = False

def get_connection():
    try:
        if test == False:
            connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="Anshuman_046",
                database="omnis",
                port=3306
            )
        else:
            connection = mysql.connector.connect(
                host=os.getenv("DB_HOST", "127.0.0.1"),
                port=int(os.getenv("DB_PORT", 3306)),
                user=os.getenv("DB_USER", "root"),
                password=os.getenv("DB_PASSWORD", "your_local_password"),
                database=os.getenv("DB_NAME", "your_local_db"),
                ssl_ca=os.getenv("SSL_CA_PATH"),
                ssl_mode = "VERIFY_IDENTITY"
            )

        if connection.is_connected():
            print("MySQL connected successfully!")
            return connection

    except Error as e:
        print(f"Database connection error: {e}")

    return None
