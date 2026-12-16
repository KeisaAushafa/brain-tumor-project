
from pathlib import Path
from PIL import Image

# Lokasi folder proyek
BASE_DIR = Path(__file__).resolve().parent

# Folder dataset asli
INPUT_DIR = BASE_DIR

# Folder hasil preprocessing
OUTPUT_DIR = BASE_DIR / "preprocessed"

# Ukuran gambar
IMAGE_SIZE = (224, 224)

# Format gambar yang diproses
EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}


def preprocessing_dataset():

    total_berhasil = 0
    total_gagal = 0

    print("=" * 45)
    print("PREPROCESSING DATASET BRAIN TUMOR")
    print("=" * 45)

    # Memproses train dan test
    for split in ["train", "test"]:

        split_dir = INPUT_DIR / split

        if not split_dir.exists():
            print("Folder tidak ditemukan:", split)
            continue

        for kategori_dir in split_dir.iterdir():

            if not kategori_dir.is_dir():
                continue

            kategori = kategori_dir.name

            output_kategori = (
                OUTPUT_DIR / split / kategori
            )

            output_kategori.mkdir(
                parents=True,
                exist_ok=True
            )

            print(f"\nMemproses {split} - {kategori}")

            for file in kategori_dir.iterdir():

                if file.suffix.lower() not in EXTENSIONS:
                    continue

                try:
                    with Image.open(file) as img:

                        # Mengubah gambar menjadi RGB
                        img = img.convert("RGB")

                        # Mengubah ukuran gambar
                        img = img.resize(
                            IMAGE_SIZE,
                            Image.Resampling.LANCZOS
                        )

                        # Menyimpan hasil preprocessing
                        output_file = (
                            output_kategori /
                            (file.stem + ".jpg")
                        )

                        img.save(
                            output_file,
                            "JPEG",
                            quality=95
                        )

                        total_berhasil += 1

                except Exception as error:

                    total_gagal += 1

                    print(
                        "Gagal memproses:",
                        file.name,
                        error
                    )

    print("\n" + "=" * 45)
    print("PREPROCESSING SELESAI")
    print("=" * 45)
    print("Gambar berhasil:", total_berhasil)
    print("Gambar gagal:", total_gagal)
    print("Ukuran gambar:", IMAGE_SIZE)
    print("Folder hasil:", OUTPUT_DIR)
    print("=" * 45)


if __name__ == "__main__":
    preprocessing_dataset()
