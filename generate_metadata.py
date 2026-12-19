
import csv
import hashlib
import json

from PIL import Image

from config import (
    CLEAN_DIR,
    METADATA_DIR,
    IMAGE_EXTENSIONS
)


def sha256_file(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def main():

    if not CLEAN_DIR.exists():
        raise FileNotFoundError(
            "Dataset bersih belum tersedia. "
            "Jalankan prepare_dataset.py terlebih dahulu."
        )

    METADATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    rows = []

    for split_dir in sorted(CLEAN_DIR.iterdir()):

        if not split_dir.is_dir():
            continue

        split = split_dir.name

        for class_dir in sorted(split_dir.iterdir()):

            if not class_dir.is_dir():
                continue

            label = class_dir.name

            for image_path in sorted(class_dir.rglob("*")):

                if (
                    not image_path.is_file()
                    or image_path.suffix.lower() not in IMAGE_EXTENSIONS
                ):
                    continue

                try:

                    with Image.open(image_path) as image:

                        width, height = image.size
                        color_mode = image.mode
                        image_format = (
                            image.format
                            or image_path.suffix.lstrip(".").upper()
                        )

                    rows.append({

                        "image_id": f"IMG{len(rows) + 1:06d}",

                        "filename": image_path.name,

                        "label": label,

                        "split": split,

                        "category": "Brain Tumor MRI",

                        "format": image_format.lower(),

                        "width": width,

                        "height": height,

                        "color_mode": color_mode,

                        "relative_path": (
                            image_path
                            .relative_to(CLEAN_DIR.parent)
                            .as_posix()
                        ),

                        "file_size_bytes": image_path.stat().st_size,

                        "sha256": sha256_file(image_path)

                    })

                except Exception as error:

                    print(
                        f"Gagal membaca {image_path}: {error}"
                    )

    if not rows:
        raise RuntimeError("Metadata tidak ditemukan.")

    csv_path = METADATA_DIR / "metadata.csv"

    with csv_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys()
        )

        writer.writeheader()
        writer.writerows(rows)

    json_path = METADATA_DIR / "metadata.json"

    json_path.write_text(
        json.dumps(
            rows,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("Metadata berhasil dibuat.")
    print("Jumlah gambar:", len(rows))
    print("CSV:", csv_path)
    print("JSON:", json_path)


if __name__ == "__main__":
    main()
