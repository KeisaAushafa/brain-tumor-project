
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from database_connection import connect_database

from config import VISUALIZATION_DIR


def main():

    VISUALIZATION_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = None

    try:

        connection = connect_database()

        # Data jumlah berdasarkan kelas

        by_label = pd.read_sql("""

            SELECT
                label,
                COUNT(*) AS jumlah

            FROM images

            GROUP BY label

            ORDER BY label

        """, connection)

        # Data berdasarkan pembagian dataset

        by_split = pd.read_sql("""

            SELECT
                split_name AS split,
                COUNT(*) AS jumlah

            FROM images

            GROUP BY split_name

            ORDER BY FIELD(
                split_name,
                'train',
                'val',
                'test'
            )

        """, connection)

        # Distribusi kelas pada setiap split

        detail = pd.read_sql("""

            SELECT
                label,
                split_name AS split,
                COUNT(*) AS jumlah

            FROM images

            GROUP BY label, split_name

            ORDER BY label

        """, connection)

        # Resolusi gambar

        dimensions = pd.read_sql("""

            SELECT
                width,
                height

            FROM images

        """, connection)

        # VISUALISASI 1
        # Distribusi jumlah gambar per kelas

        fig, ax = plt.subplots(
            figsize=(9, 5)
        )

        bars = ax.bar(
            by_label["label"],
            by_label["jumlah"]
        )

        ax.bar_label(
            bars,
            padding=3
        )

        ax.set_title(
            "Distribusi Jumlah Gambar per Kelas"
        )

        ax.set_xlabel("Kelas")
        ax.set_ylabel("Jumlah Gambar")

        ax.grid(
            axis="y",
            alpha=0.25
        )

        fig.tight_layout()

        fig.savefig(
            VISUALIZATION_DIR /
            "01_distribusi_kelas.png",
            dpi=300
        )

        plt.close(fig)

        # VISUALISASI 2
        # Distribusi train validation test

        fig, ax = plt.subplots(
            figsize=(8, 5)
        )

        bars = ax.bar(
            by_split["split"],
            by_split["jumlah"]
        )

        ax.bar_label(
            bars,
            padding=3
        )

        ax.set_title(
            "Distribusi Dataset Train, Validation, dan Test"
        )

        ax.set_xlabel("Pembagian Dataset")
        ax.set_ylabel("Jumlah Gambar")

        ax.grid(
            axis="y",
            alpha=0.25
        )

        fig.tight_layout()

        fig.savefig(
            VISUALIZATION_DIR /
            "02_distribusi_split.png",
            dpi=300
        )

        plt.close(fig)

        # VISUALISASI 3
        # Distribusi setiap kelas pada setiap split

        pivot = detail.pivot(
            index="label",
            columns="split",
            values="jumlah"
        ).fillna(0)

        pivot = pivot.reindex(
            columns=["train", "val", "test"],
            fill_value=0
        )

        fig, ax = plt.subplots(
            figsize=(10, 6)
        )

        pivot.plot(
            kind="bar",
            ax=ax
        )

        ax.set_title(
            "Distribusi Kelas pada Train, Validation, dan Test"
        )

        ax.set_xlabel("Kelas")
        ax.set_ylabel("Jumlah Gambar")

        ax.tick_params(
            axis="x",
            rotation=0
        )

        ax.legend(title="Split")

        ax.grid(
            axis="y",
            alpha=0.25
        )

        fig.tight_layout()

        fig.savefig(
            VISUALIZATION_DIR /
            "03_distribusi_kelas_per_split.png",
            dpi=300
        )

        plt.close(fig)

        # VISUALISASI 4
        # Distribusi resolusi gambar

        fig, ax = plt.subplots(
            figsize=(8, 5)
        )

        ax.hist(
            dimensions["width"],
            bins=25,
            alpha=0.65,
            label="Lebar"
        )

        ax.hist(
            dimensions["height"],
            bins=25,
            alpha=0.65,
            label="Tinggi"
        )

        ax.set_title(
            "Distribusi Resolusi Gambar MRI Asli"
        )

        ax.set_xlabel("Ukuran Piksel")
        ax.set_ylabel("Frekuensi")

        ax.legend()
        ax.grid(
            axis="y",
            alpha=0.25
        )

        fig.tight_layout()

        fig.savefig(
            VISUALIZATION_DIR /
            "04_distribusi_resolusi.png",
            dpi=300
        )

        plt.close(fig)

        print(
            "Empat visualisasi berhasil dibuat."
        )

        print(
            "Lokasi:",
            VISUALIZATION_DIR
        )

    finally:

        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    main()
