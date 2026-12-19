import json
from pathlib import Path

import pickle
import numpy as np
from PIL import Image, ImageDraw, ImageFont


BASE_DIR = Path(__file__).resolve().parent
TRAIN_DIR = BASE_DIR / "train" / "train"
TEST_DIR = BASE_DIR / "test" / "test"
MODEL_DIR = BASE_DIR / "hasil_model"
CLASS_NAMES = ["glioma", "meningioma", "notumor", "pituitary"]


def extract_features(image_path):
    with Image.open(image_path).convert("RGB") as image:
        resized = image.resize((32, 32), Image.Resampling.BILINEAR)
        pixels = np.asarray(resized, dtype=np.float32) / 255.0
        gray = np.asarray(
            resized.convert("L").resize((16, 16)),
            dtype=np.float32
        ) / 255.0

        histograms = []
        for channel in range(3):
            histogram, _ = np.histogram(
                pixels[:, :, channel],
                bins=16,
                range=(0.0, 1.0)
            )
            histograms.extend(histogram.astype(np.float32) / 256.0)

        return np.concatenate([
            gray.flatten(),
            pixels.flatten(),
            np.asarray(histograms, dtype=np.float32)
        ])


def load_split(root):
    features = []
    labels = []

    for class_index, class_name in enumerate(CLASS_NAMES):
        folder = root / class_name
        if not folder.is_dir():
            continue

        for image_path in sorted(folder.iterdir()):
            if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".bmp"}:
                continue

            features.append(extract_features(image_path))
            labels.append(class_index)

    return np.asarray(features, dtype=np.float32), np.asarray(labels)


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    train_features, train_labels = load_split(TRAIN_DIR)
    test_features, test_labels = load_split(TEST_DIR)

    if not len(train_features) or not len(test_features):
        raise RuntimeError("Dataset training atau testing tidak ditemukan.")

    feature_mean = train_features.mean(axis=0)
    feature_std = train_features.std(axis=0)
    feature_std[feature_std < 1e-6] = 1.0

    normalized_train = (train_features - feature_mean) / feature_std
    centroids = np.vstack([
        normalized_train[train_labels == class_index].mean(axis=0)
        for class_index in range(len(CLASS_NAMES))
    ])

    normalized_test = (test_features - feature_mean) / feature_std
    distances = ((normalized_test[:, None, :] - centroids[None, :, :]) ** 2).mean(axis=2)
    predictions = distances.argmin(axis=1)
    accuracy = float(np.mean(predictions == test_labels))

    with open(MODEL_DIR / "brain_tumor_sklearn.joblib", "wb") as file:
        pickle.dump({
            "feature_mean": feature_mean,
            "feature_std": feature_std,
            "centroids": centroids,
            "classes": CLASS_NAMES
        }, file)

    (MODEL_DIR / "class_names.json").write_text(
        json.dumps(CLASS_NAMES, indent=2),
        encoding="utf-8"
    )

    report_lines = []
    for class_index, class_name in enumerate(CLASS_NAMES):
        true_positives = int(np.sum((test_labels == class_index) & (predictions == class_index)))
        false_positives = int(np.sum((test_labels != class_index) & (predictions == class_index)))
        false_negatives = int(np.sum((test_labels == class_index) & (predictions != class_index)))
        support = int(np.sum(test_labels == class_index))
        precision = true_positives / (true_positives + false_positives) if true_positives + false_positives else 0.0
        recall = true_positives / (true_positives + false_negatives) if true_positives + false_negatives else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        report_lines.append(
            f"{class_name:>12}  {precision:.4f}  {recall:.4f}  {f1:.4f}  {support}"
        )

    report = "              precision    recall  f1-score   support\n\n" + "\n".join(report_lines)
    (MODEL_DIR / "classification_report.txt").write_text(
        "CLASSIFICATION REPORT BRAIN TUMOR CLASSIFIER\n"
        "==================================================\n"
        f"Accuracy: {accuracy:.4f}\n\n"
        f"{report}",
        encoding="utf-8"
    )

    matrix = np.zeros((len(CLASS_NAMES), len(CLASS_NAMES)), dtype=np.int32)
    for true_label, predicted_label in zip(test_labels, predictions):
        matrix[int(true_label), int(predicted_label)] += 1
    np.save(MODEL_DIR / "confusion_matrix_data.npy", matrix)
    canvas_width = 980
    canvas_height = 900
    cell = 160
    left = 250
    top = 155
    canvas = Image.new("RGB", (canvas_width, canvas_height), "#f7faff")
    draw = ImageDraw.Draw(canvas)
    maximum = int(matrix.max()) if matrix.size else 1
    try:
        title_font = ImageFont.truetype("arialbd.ttf", 28)
        label_font = ImageFont.truetype("arial.ttf", 17)
        value_font = ImageFont.truetype("arialbd.ttf", 23)
    except OSError:
        title_font = ImageFont.load_default()
        label_font = ImageFont.load_default()
        value_font = ImageFont.load_default()

    title = "Confusion Matrix"
    title_bounds = draw.textbbox((0, 0), title, font=title_font)
    draw.text(
        ((canvas_width - (title_bounds[2] - title_bounds[0])) / 2, 35),
        title,
        fill="#17345a",
        font=title_font
    )

    for row_index in range(len(CLASS_NAMES)):
        for column_index in range(len(CLASS_NAMES)):
            value = int(matrix[row_index, column_index])
            strength = value / maximum if maximum else 0
            fill = (
                int(237 - strength * 153),
                int(246 - strength * 91),
                255
            )
            x0 = left + column_index * cell
            y0 = top + row_index * cell
            draw.rectangle(
                (x0, y0, x0 + cell - 4, y0 + cell - 4),
                fill=fill,
                outline="#ffffff",
                width=3
            )
            value_text = str(value)
            value_bounds = draw.textbbox((0, 0), value_text, font=value_font)
            draw.text(
                (
                    x0 + (cell - 4 - (value_bounds[2] - value_bounds[0])) / 2,
                    y0 + (cell - 4 - (value_bounds[3] - value_bounds[1])) / 2
                ),
                value_text,
                fill="#ffffff" if strength > 0.55 else "#17345a",
                font=value_font
            )

    for index, label in enumerate(CLASS_NAMES):
        label_bounds = draw.textbbox((0, 0), label, font=label_font)
        label_width = label_bounds[2] - label_bounds[0]
        draw.text(
            (left + index * cell + (cell - label_width) / 2, top - 35),
            label,
            fill="#294461",
            font=label_font
        )
        draw.text(
            (left - label_width - 20, top + index * cell + 65),
            label,
            fill="#294461",
            font=label_font
        )

    x_label = "Predicted label"
    x_bounds = draw.textbbox((0, 0), x_label, font=label_font)
    draw.text(
        (left + 2 * cell - (x_bounds[2] - x_bounds[0]) / 2, top + 4 * cell + 30),
        x_label,
        fill="#294461",
        font=label_font
    )

    canvas.save(MODEL_DIR / "confusion_matrix.png")

    print(json.dumps({
        "success": True,
        "samples": len(train_features),
        "test_samples": len(test_features),
        "accuracy": float(accuracy),
        "model": "brain_tumor_sklearn.joblib"
    }))


if __name__ == "__main__":
    main()
