import csv
import json
from pathlib import Path
from PIL import Image

# Lokasi utama proyek
BASE_DIR = Path(__file__).parent

# Dataset berada langsung di folder proyek
DATASET_DIR = BASE_DIR

# Folder untuk menyimpan hasil metadata
OUTPUT_DIR = BASE_DIR / "metadata"
OUTPUT_DIR.mkdir(exist_ok=True)

metadata = []

print("Mulai membaca dataset gambar MRI...\n")

# Membaca folder train dan test
for split in ["train", "test"]:

    split_dir = DATASET_DIR / split

    # Membaca setiap kategori
    for class_dir in sorted(split_dir.iterdir()):

        if not class_dir.is_dir():
            continue

        label = class_dir.name

        print(f"Membaca kategori: {split}/{label}")

        # Membaca setiap gambar
        for image_path in sorted(class_dir.iterdir()):

            if image_path.suffix.lower() not in [
                ".jpg", ".jpeg", ".png"
            ]:
                continue

            try:
                with Image.open(image_path) as img:
                    width, height = img.size
                    color_mode = img.mode

                data = {
                    "image_id": f"IMG{len(metadata)+1:05d}",
                    "filename": image_path.name,
                    "label": label,
                    "split": split,
                    "category": "Brain Tumor MRI",
                    "format": image_path.suffix.lower(),
                    "width": width,
                    "height": height,
                    "color_mode": color_mode,
                    "relative_path": str(
                        image_path.relative_to(BASE_DIR)
                    ).replace("\\", "/"),
                    "file_size_bytes": image_path.stat().st_size
                }

                metadata.append(data)

            except Exception as error:
                print(f"Gagal membaca {image_path.name}: {error}")

# Simpan metadata dalam format CSV
csv_file = OUTPUT_DIR / "metadata.csv"

if metadata:
    with open(csv_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=metadata[0].keys()
        )
        writer.writeheader()
        writer.writerows(metadata)

# Simpan metadata dalam format JSON
json_file = OUTPUT_DIR / "metadata.json"

with open(json_file, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4, ensure_ascii=False)

# Menampilkan ringkasan
print("\n================================")
print("PEMBUATAN METADATA SELESAI")
print("================================")

print(f"Total gambar berhasil dibaca: {len(metadata)}")

for label in sorted(set(item["label"] for item in metadata)):
    total = sum(1 for item in metadata if item["label"] == label)
    print(f"{label}: {total} gambar")

print("\nHasil metadata:")
print(csv_file)
print(json_file)
