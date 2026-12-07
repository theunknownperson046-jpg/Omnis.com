from DataBase import get_connection

def create_table():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS person (
            user VARCHAR(150) PRIMARY KEY,
            password VARCHAR(100) NOT NULL,
            bal DECIMAL(12,2) DEFAULT 0.00
        )
    """)

    connection.commit()

    print("UID table created successfully!")

    cursor.close()
    connection.close()


if __name__ == "__main__":
    create_table()
