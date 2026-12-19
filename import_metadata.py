
import csv

from mysql.connector import Error

from database_connection import connect_database
from config import METADATA_DIR


INSERT_SQL = """

INSERT INTO images (

    image_id,
    filename,
    label,
    split_name,
    category,
    image_format,
    width,
    height,
    color_mode,
    relative_path,
    file_size_bytes,
    sha256

)

VALUES (

    %(image_id)s,
    %(filename)s,
    %(label)s,
    %(split)s,
    %(category)s,
    %(format)s,
    %(width)s,
    %(height)s,
    %(color_mode)s,
    %(relative_path)s,
    %(file_size_bytes)s,
    %(sha256)s

)

ON DUPLICATE KEY UPDATE

    filename = VALUES(filename),
    label = VALUES(label),
    split_name = VALUES(split_name),
    category = VALUES(category),
    image_format = VALUES(image_format),
    width = VALUES(width),
    height = VALUES(height),
    color_mode = VALUES(color_mode),
    relative_path = VALUES(relative_path),
    file_size_bytes = VALUES(file_size_bytes)

"""


def main():

    csv_path = METADATA_DIR / "metadata.csv"

    if not csv_path.exists():
        raise FileNotFoundError(
            "metadata.csv belum tersedia."
        )

    connection = None
    cursor = None

    try:

        connection = connect_database()

        cursor = connection.cursor()

        with csv_path.open(
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            rows = list(reader)

        if not rows:
            raise RuntimeError("Metadata kosong.")

        cursor.executemany(
            INSERT_SQL,
            rows
        )

        connection.commit()

        print(
            "Berhasil mengimpor metadata:",
            len(rows)
        )

    except (Error, OSError, ValueError) as error:

        if connection:
            connection.rollback()

        print("Import gagal:", error)

        raise

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    main()
