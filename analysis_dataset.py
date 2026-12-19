
import pandas as pd

from database_connection import connect_database

from config import VISUALIZATION_DIR


QUERIES = {

    "jumlah_label": """

        SELECT
            label,
            COUNT(*) AS jumlah,

            ROUND(
                COUNT(*) * 100.0 /
                (SELECT COUNT(*) FROM images),
                2
            ) AS persentase

        FROM images

        GROUP BY label

        ORDER BY label

    """,

    "jumlah_split": """

        SELECT
            split_name AS split,
            COUNT(*) AS jumlah,

            ROUND(
                COUNT(*) * 100.0 /
                (SELECT COUNT(*) FROM images),
                2
            ) AS persentase

        FROM images

        GROUP BY split_name

        ORDER BY FIELD(
            split_name,
            'train',
            'val',
            'test'
        )

    """,

    "distribusi_detail": """

        SELECT
            label,
            split_name AS split,
            COUNT(*) AS jumlah

        FROM images

        GROUP BY label, split_name

        ORDER BY label

    """,

    "statistik_gambar": """

        SELECT

            split_name AS split,

            COUNT(*) AS jumlah_gambar,

            ROUND(AVG(width), 2) AS rata_rata_lebar,

            ROUND(AVG(height), 2) AS rata_rata_tinggi,

            ROUND(
                AVG(file_size_bytes) / 1024,
                2
            ) AS rata_rata_ukuran_kb,

            MIN(width) AS lebar_min,

            MAX(width) AS lebar_max,

            MIN(height) AS tinggi_min,

            MAX(height) AS tinggi_max

        FROM images

        GROUP BY split_name

    """,

    "kualitas_data": """

        SELECT

            COUNT(*) AS total_gambar,

            SUM(
                width IS NULL OR height IS NULL
            ) AS dimensi_kosong,

            SUM(
                width <= 0 OR height <= 0
            ) AS dimensi_tidak_valid,

            COUNT(DISTINCT sha256) AS hash_unik

        FROM images

    """

}


def main():

    VISUALIZATION_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = None

    try:

        connection = connect_database()

        for name, query in QUERIES.items():

            df = pd.read_sql(
                query,
                connection
            )

            print("\n", name.upper())

            print(
                df.to_string(index=False)
            )

            output_path = (
                VISUALIZATION_DIR /
                f"{name}.csv"
            )

            df.to_csv(
                output_path,
                index=False
            )

        print(
            "\nAnalisis dataset berhasil."
        )

    finally:

        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    main()
