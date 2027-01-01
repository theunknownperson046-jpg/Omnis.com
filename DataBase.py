import mysql.connector
from mysql.connector import Error
import os

test = os.getenv("test", "True") == "True"

def get_connection():
    try:
        if test == True:
            ''''
            connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="Anshuman_046",
                database="omnis",
                port=3306
            )
            '''
            connection = mysql.connector.connect(
                host=os.getenv("DB_HOST", "gateway01.ap-southeast-1.prod.aws.tidbcloud.com"),
                port=int(os.getenv("DB_PORT", 4000)),
                user=os.getenv("DB_USER", "fKP5LE3nCN9DCKG.root"),
                password=os.getenv("DB_PASSWORD", "Ce303sSzhd0pFq9B"),
                database=os.getenv("DB_NAME", "omnis"),
                ssl_ca=os.getenv("SSL_CA_PATH", "SSL_CA/isrgrootx1.pem"),
                #ssl_mode = "VERIFY_IDENTITY"
            )
        else:
            connection = mysql.connector.connect(
                host=os.getenv("DB_HOST"),
                port=int(os.getenv("DB_PORT")),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                database=os.getenv("DB_NAME"),
                ssl_ca=os.getenv("SSL_CA_PATH"),
                #ssl_mode = "VERIFY_IDENTITY"
            )

        if connection.is_connected():
            print("MySQL connected successfully!")
            return connection

    except Error as e:
        print(f"Database connection error: {e}")

    return None
