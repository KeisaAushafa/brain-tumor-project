
import mysql.connector

from mysql.connector import Error

from config import (
    MYSQL_CONFIG,
    DATABASE_NAME
)


def main():

    connection = None
    cursor = None

    try:

        connection = mysql.connector.connect(
            **MYSQL_CONFIG
        )

        cursor = connection.cursor()

        cursor.execute(
            f"""
            CREATE DATABASE IF NOT EXISTS
            `{DATABASE_NAME}`
            CHARACTER SET utf8mb4
            COLLATE utf8mb4_unicode_ci
            """
        )

        print("Database berhasil dibuat.")

    except Error as error:

        print("Error database:", error)
        raise

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    config = dict(MYSQL_CONFIG)
    config["database"] = DATABASE_NAME

    connection = None
    cursor = None

    try:

        connection = mysql.connector.connect(
            **config
        )

        cursor = connection.cursor()

        cursor.execute("""

            CREATE TABLE IF NOT EXISTS images (

                image_id VARCHAR(20) PRIMARY KEY,

                filename VARCHAR(255) NOT NULL,

                label VARCHAR(50) NOT NULL,

                split_name VARCHAR(20) NOT NULL,

                category VARCHAR(100),

                image_format VARCHAR(20),

                width INT,

                height INT,

                color_mode VARCHAR(20),

                relative_path VARCHAR(500) NOT NULL,

                file_size_bytes BIGINT,

                sha256 CHAR(64) NOT NULL UNIQUE,

                created_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP,

                INDEX idx_label (label),

                INDEX idx_split (split_name),

                INDEX idx_label_split (label, split_name)

            ) ENGINE=InnoDB

        """)

        connection.commit()

        print("Tabel images berhasil dibuat.")

    except Error as error:

        print("Error tabel:", error)
        raise

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    main()
