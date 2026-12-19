
import mysql.connector

from config import (
    MYSQL_CONFIG,
    DATABASE_NAME
)


def connect_database():

    config = dict(MYSQL_CONFIG)

    config["database"] = DATABASE_NAME

    return mysql.connector.connect(**config)


def main():

    connection = None
    cursor = None

    try:

        connection = connect_database()

        cursor = connection.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM images"
        )

        total = cursor.fetchone()[0]

        print("Koneksi MySQL berhasil.")

        print(
            "Jumlah metadata gambar:",
            total
        )

    except mysql.connector.Error as error:

        print("Koneksi gagal:", error)

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    main()
