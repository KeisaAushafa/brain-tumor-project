
import mysql.connector

def connect_database():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="brain_tumor_db"
        )

        if connection.is_connected():
            print("Koneksi MySQL berhasil!")

            cursor = connection.cursor()

            cursor.execute("SELECT COUNT(*) FROM images")
            total = cursor.fetchone()[0]

            print("Total data gambar MRI:", total)

            cursor.close()
            connection.close()

    except mysql.connector.Error as error:
        print("Koneksi database gagal:", error)


if __name__ == "__main__":
    connect_database()
