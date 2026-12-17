
import os
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# 1. KONFIGURASI
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "visualisasi")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==========================================
# 2. KONEKSI DATABASE
# ==========================================

def analyze_dataset():

    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="brain_tumor_db"
        )

        print("\n====================================")
        print("ANALISIS DATASET BRAIN TUMOR")
        print("====================================")

        # ==========================================
        # 3. TOTAL GAMBAR
        # ==========================================

        query_total = """
            SELECT COUNT(*) AS total
            FROM images
        """

        df_total = pd.read_sql(query_total, connection)
        total = df_total["total"][0]

        print("\nTotal seluruh gambar:", total)

        # ==========================================
        # 4. DISTRIBUSI LABEL
        # ==========================================

        query_label = """
            SELECT label, COUNT(*) AS jumlah
            FROM images
            GROUP BY label
            ORDER BY label
        """

        df_label = pd.read_sql(query_label, connection)

        print("\nJumlah gambar berdasarkan jenis tumor:")
        print(df_label.to_string(index=False))

        df_label.to_csv(
            os.path.join(OUTPUT_DIR, "jumlah_label.csv"),
            index=False
        )

        # Grafik distribusi label
        plt.figure(figsize=(9, 6))

        plt.bar(
            df_label["label"],
            df_label["jumlah"]
        )

        plt.title("Distribusi Label Dataset Brain Tumor")
        plt.xlabel("Jenis Kategori")
        plt.ylabel("Jumlah Gambar")
        plt.grid(axis="y", alpha=0.3)

        for i, value in enumerate(df_label["jumlah"]):
            plt.text(i, value + 15, str(value), ha="center")

        plt.tight_layout()
        plt.savefig(
            os.path.join(OUTPUT_DIR, "distribusi_label.png"),
            dpi=300
        )
        plt.close()

        # ==========================================
        # 5. DISTRIBUSI SPLIT
        # ==========================================

        query_split = """
            SELECT split, COUNT(*) AS jumlah
            FROM images
            GROUP BY split
            ORDER BY split
        """

        df_split = pd.read_sql(query_split, connection)

        print("\nJumlah gambar berdasarkan split:")
        print(df_split.to_string(index=False))

        df_split.to_csv(
            os.path.join(OUTPUT_DIR, "jumlah_split.csv"),
            index=False
        )

        plt.figure(figsize=(8, 6))

        plt.bar(
            df_split["split"],
            df_split["jumlah"]
        )

        plt.title("Distribusi Pembagian Dataset")
        plt.xlabel("Pembagian Dataset")
        plt.ylabel("Jumlah Gambar")
        plt.grid(axis="y", alpha=0.3)

        for i, value in enumerate(df_split["jumlah"]):
            plt.text(i, value + 20, str(value), ha="center")

        plt.tight_layout()
        plt.savefig(
            os.path.join(OUTPUT_DIR, "distribusi_split.png"),
            dpi=300
        )
        plt.close()

        # ==========================================
        # 6. DISTRIBUSI TRAIN DAN TEST BERDASARKAN LABEL
        # ==========================================

        query_detail = """
            SELECT split, label, COUNT(*) AS jumlah
            FROM images
            GROUP BY split, label
            ORDER BY split, label
        """

        df_detail = pd.read_sql(query_detail, connection)

        print("\nDistribusi kategori train dan test:")
        print(df_detail.to_string(index=False))

        df_detail.to_csv(
            os.path.join(OUTPUT_DIR, "distribusi_detail.csv"),
            index=False
        )

        pivot_data = df_detail.pivot(
            index="label",
            columns="split",
            values="jumlah"
        ).fillna(0)

        pivot_data.plot(
            kind="bar",
            figsize=(10, 6)
        )

        plt.title("Distribusi Label pada Train dan Test")
        plt.xlabel("Jenis Kategori")
        plt.ylabel("Jumlah Gambar")
        plt.xticks(rotation=0)
        plt.legend(title="Dataset")
        plt.grid(axis="y", alpha=0.3)

        plt.tight_layout()
        plt.savefig(
            os.path.join(
                OUTPUT_DIR,
                "distribusi_train_test_label.png"
            ),
            dpi=300
        )
        plt.close()

        # ==========================================
        # 7. HASIL
        # ==========================================

        print("\n====================================")
        print("ANALISIS DATASET SELESAI")
        print("====================================")

        print("Total dataset:", total)
        print("Lokasi hasil:", OUTPUT_DIR)

        print("\nFile berhasil dibuat:")
        for filename in os.listdir(OUTPUT_DIR):
            print("-", filename)

        connection.close()

    except Exception as error:
        print("\nTerjadi kesalahan:", error)


if __name__ == "__main__":
    analyze_dataset()
