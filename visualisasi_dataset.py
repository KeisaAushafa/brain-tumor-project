
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import os

def visualisasi_dataset():
    connection = None

    try:
        print("Menghubungkan ke database MySQL...")

        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="brain_tumor_db"
        )

        # Mengambil data dari database
        query = "SELECT label, split FROM images"
        df = pd.read_sql(query, connection)

        connection.close()
        connection = None

        print("Koneksi database berhasil!")
        print("Total data:", len(df))

        # Membuat folder visualisasi
        os.makedirs("visualisasi", exist_ok=True)

        # Menghitung jumlah data
        jumlah_label = df["label"].value_counts()
        jumlah_split = df["split"].value_counts()

        distribusi = pd.crosstab(
            df["label"],
            df["split"]
        )

        # Membuat tampilan 4 grafik sekaligus
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))

        fig.suptitle(
            "VISUALISASI DATASET BRAIN TUMOR",
            fontsize=16,
            fontweight="bold"
        )

        # 1. Grafik jumlah kategori tumor
        jumlah_label.plot(
            kind="bar",
            ax=axes[0, 0]
        )

        axes[0, 0].set_title(
            "Jumlah Gambar Berdasarkan Kategori Tumor"
        )
        axes[0, 0].set_xlabel("Kategori Tumor")
        axes[0, 0].set_ylabel("Jumlah Gambar")
        axes[0, 0].tick_params(axis="x", rotation=0)

        # 2. Grafik persentase kategori tumor
        jumlah_label.plot(
            kind="pie",
            autopct="%1.1f%%",
            startangle=90,
            ax=axes[0, 1]
        )

        axes[0, 1].set_title(
            "Persentase Kategori Brain Tumor"
        )
        axes[0, 1].set_ylabel("")

        # 3. Grafik perbandingan train dan test
        jumlah_split.plot(
            kind="bar",
            ax=axes[1, 0]
        )

        axes[1, 0].set_title(
            "Perbandingan Dataset Train dan Test"
        )
        axes[1, 0].set_xlabel("Pembagian Dataset")
        axes[1, 0].set_ylabel("Jumlah Gambar")
        axes[1, 0].tick_params(axis="x", rotation=0)

        # 4. Grafik distribusi kategori train dan test
        distribusi.plot(
            kind="bar",
            ax=axes[1, 1]
        )

        axes[1, 1].set_title(
            "Distribusi Kategori Train dan Test"
        )
        axes[1, 1].set_xlabel("Kategori Tumor")
        axes[1, 1].set_ylabel("Jumlah Gambar")
        axes[1, 1].tick_params(axis="x", rotation=0)
        axes[1, 1].legend(title="Dataset")

        # Mengatur tata letak grafik
        plt.tight_layout(rect=[0, 0, 1, 0.95])

        # Menyimpan seluruh grafik
        plt.savefig(
            "visualisasi/semua_grafik.png",
            dpi=300,
            bbox_inches="tight"
        )

        # Menampilkan seluruh grafik sekaligus
        plt.show()

        print("\n====================================")
        print("VISUALISASI DATASET BERHASIL")
        print("====================================")
        print("Total gambar:", len(df))
        print("Jumlah kategori:", len(jumlah_label))
        print("Jumlah pembagian:", len(jumlah_split))
        print("Grafik tersimpan di folder visualisasi.")
        print("File: semua_grafik.png")
        print("====================================")

    except Exception as error:
        print("Terjadi kesalahan:", error)

    finally:
        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    visualisasi_dataset()
