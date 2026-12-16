
import mysql.connector
from mysql.connector import Error


def create_database():
    connection = None
    cursor = None

    try:
        # Koneksi ke MySQL XAMPP
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=""
        )

        if connection.is_connected():
            print("Berhasil terhubung ke MySQL!")

        cursor = connection.cursor()

        # Membuat database
        cursor.execute("""
            CREATE DATABASE IF NOT EXISTS brain_tumor_db
            CHARACTER SET utf8mb4
            COLLATE utf8mb4_general_ci
        """)

        print("Database brain_tumor_db berhasil dibuat!")

        # Menggunakan database
        cursor.execute("USE brain_tumor_db")

        # Membuat tabel images
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS images (
                image_id VARCHAR(20) PRIMARY KEY,
                filename VARCHAR(255),
                label VARCHAR(50),
                split VARCHAR(20),
                category VARCHAR(100),
                format VARCHAR(20),
                width INT,
                height INT,
                color_mode VARCHAR(20),
                relative_path VARCHAR(500),
                file_size_bytes BIGINT
            )
        """)

        print("Tabel images berhasil dibuat!")
        print("================================")
        print("PEMBUATAN DATABASE SELESAI")
        print("Database : brain_tumor_db")
        print("Tabel    : images")
        print("================================")

    except Error as e:
        print("Terjadi kesalahan MySQL:", e)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
            print("Koneksi MySQL ditutup.")


if __name__ == "__main__":
    create_database()
