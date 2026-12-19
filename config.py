
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

RAW_SPLITS = ("train", "test")
CLEAN_DIR = BASE_DIR / "dataset_clean"
PREPROCESSED_DIR = BASE_DIR / "preprocessed"
METADATA_DIR = BASE_DIR / "metadata"
VISUALIZATION_DIR = BASE_DIR / "visualisasi"
MODEL_DIR = BASE_DIR / "hasil_model"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16
EPOCHS = 30
RANDOM_SEED = 42

TRAIN_RATIO = 0.70
VALIDATION_RATIO = 0.15
TEST_RATIO = 0.15

CLASS_NAMES = (
    "glioma",
    "meningioma",
    "notumor",
    "pituitary"
)

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp"
}

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
}

DATABASE_NAME = "brain_tumor_db"
