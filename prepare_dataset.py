
import shutil

from PIL import Image, ImageOps

from config import (
    CLEAN_DIR,
    PREPROCESSED_DIR,
    IMAGE_SIZE,
    IMAGE_EXTENSIONS
)


def main():

    if not CLEAN_DIR.exists():
        raise FileNotFoundError(
            "Dataset bersih tidak ditemukan."
        )

    if PREPROCESSED_DIR.exists():
        shutil.rmtree(PREPROCESSED_DIR)

    success = 0
    failed = 0

    for split_dir in sorted(CLEAN_DIR.iterdir()):

        if not split_dir.is_dir():
            continue

        for class_dir in sorted(split_dir.iterdir()):

            if not class_dir.is_dir():
                continue

            output_dir = (
                PREPROCESSED_DIR /
                split_dir.name /
                class_dir.name
            )

            output_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            for source in sorted(class_dir.rglob("*")):

                if (
                    not source.is_file()
                    or source.suffix.lower() not in IMAGE_EXTENSIONS
                ):
                    continue

                try:

                    with Image.open(source) as image:

                        image = image.convert("RGB")

                        image = ImageOps.pad(
                            image,
                            IMAGE_SIZE,
                            method=Image.Resampling.LANCZOS,
                            color=(0, 0, 0),
                            centering=(0.5, 0.5)
                        )

                        output_path = (
                            output_dir /
                            f"{source.stem}.jpg"
                        )

                        image.save(
                            output_path,
                            "JPEG",
                            quality=95
                        )

                    success += 1

                except Exception as error:

                    failed += 1

                    print(
                        f"Gagal memproses {source}: {error}"
                    )

    print("=" * 50)
    print("PREPROCESSING SELESAI")
    print("Berhasil:", success)
    print("Gagal:", failed)
    print("Ukuran:", IMAGE_SIZE)
    print("Output:", PREPROCESSED_DIR)
    print("=" * 50)


if __name__ == "__main__":
    main()
