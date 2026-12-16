
import mysql.connector

def analyze_dataset():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="brain_tumor_db"
        )

        cursor = connection.cursor()

        print("\n====================================")
        print("ANALISIS DATASET BRAIN TUMOR")
        print("====================================")

        # 1. Total seluruh gambar
        cursor.execute("SELECT COUNT(*) FROM images")
        total = cursor.fetchone()[0]

        print("\nTotal seluruh gambar:", total)

        # 2. Jumlah gambar berdasarkan label
        print("\nJumlah gambar berdasarkan jenis tumor:")
        cursor.execute("""
            SELECT label, COUNT(*)
            FROM images
            GROUP BY label
            ORDER BY label
        """)

        for label, jumlah in cursor.fetchall():
            print(f"{label}: {jumlah} gambar")

        # 3. Jumlah gambar berdasarkan split
        print("\nJumlah gambar berdasarkan pembagian dataset:")
        cursor.execute("""
            SELECT split, COUNT(*)
            FROM images
            GROUP BY split
        """)

        for split, jumlah in cursor.fetchall():
            print(f"{split}: {jumlah} gambar")

        # 4. Distribusi label pada train dan test
        print("\nDistribusi kategori train dan test:")
        cursor.execute("""
            SELECT split, label, COUNT(*)
            FROM images
            GROUP BY split, label
            ORDER BY split, label
        """)

        for split, label, jumlah in cursor.fetchall():
            print(f"{split} - {label}: {jumlah} gambar")

        print("\n====================================")
        print("ANALISIS DATASET SELESAI")
        print("====================================")

        cursor.close()
        connection.close()

    except mysql.connector.Error as error:
        print("Terjadi kesalahan:", error)


if __name__ == "__main__":
    analyze_dataset()
