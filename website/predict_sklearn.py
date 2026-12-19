import argparse
import json
from pathlib import Path

import pickle
import numpy as np
from PIL import Image, ImageFilter


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "hasil_model" / "brain_tumor_sklearn.joblib"


def extract_features(image):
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
    ]).reshape(1, -1)


def predict_probabilities(image, feature_mean, feature_std, centroids):
    features = extract_features(image)
    normalized = (features - feature_mean) / feature_std
    distances = ((normalized[:, None, :] - centroids[None, :, :]) ** 2).mean(axis=2)[0]
    logits = -distances
    logits = logits - logits.max()
    exp_logits = np.exp(logits)
    return exp_logits / exp_logits.sum()


def create_occlusion_map(image, baseline_probabilities, class_index, payload, output_path):
    resized = image.resize((32, 32), Image.Resampling.BILINEAR)
    pixels = np.asarray(resized, dtype=np.float32) / 255.0
    importance = np.zeros((32, 32), dtype=np.float32)
    coverage = np.zeros((32, 32), dtype=np.float32)
    patch_size = 8
    stride = 4

    for top in range(0, 32 - patch_size + 1, stride):
        for left in range(0, 32 - patch_size + 1, stride):
            occluded = pixels.copy()
            occluded[top:top + patch_size, left:left + patch_size] = 0.5
            occluded_image = Image.fromarray(
                np.clip(occluded * 255, 0, 255).astype(np.uint8),
                mode="RGB"
            )
            occluded_probabilities = predict_probabilities(
                occluded_image,
                payload["feature_mean"],
                payload["feature_std"],
                payload["centroids"]
            )
            score = abs(
                float(baseline_probabilities[class_index])
                - float(occluded_probabilities[class_index])
            )
            importance[top:top + patch_size, left:left + patch_size] += score
            coverage[top:top + patch_size, left:left + patch_size] += 1

    importance /= np.maximum(coverage, 1)
    maximum = float(importance.max())
    if maximum <= 1e-8:
        raise ValueError("Peta area tidak dapat dibuat karena respons model terlalu seragam.")

    heatmap = Image.fromarray(
        np.uint8((importance / maximum) * 255),
        mode="L"
    ).filter(
        ImageFilter.GaussianBlur(radius=1.5)
    ).resize(
        image.size,
        Image.Resampling.BICUBIC
    )
    heat = np.asarray(heatmap, dtype=np.float32) / 255.0

    overlay = np.zeros((image.height, image.width, 4), dtype=np.uint8)
    overlay[:, :, 0] = 255
    overlay[:, :, 1] = np.uint8(220 * (1.0 - heat))
    overlay[:, :, 2] = 20
    overlay[:, :, 3] = np.uint8(165 * heat)

    heat_layer = Image.fromarray(overlay, mode="RGBA")
    Image.alpha_composite(
        image.convert("RGBA"),
        heat_layer
    ).convert("RGB").save(output_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--explanation-output")
    args = parser.parse_args()

    try:
        if not MODEL_PATH.is_file():
            raise FileNotFoundError(
                "Model sklearn belum tersedia. Jalankan train_sklearn.py."
            )

        with open(MODEL_PATH, "rb") as file:
            payload = pickle.load(file)

        feature_mean = payload["feature_mean"]
        feature_std = payload["feature_std"]
        centroids = payload["centroids"]
        classes = payload["classes"]

        with Image.open(args.image) as source:
            image = source.convert("RGB")

        probabilities = predict_probabilities(
            image,
            feature_mean,
            feature_std,
            centroids
        )
        index = int(np.argmax(probabilities))
        explanation = None
        explanation_warning = None

        if args.explanation_output:
            try:
                create_occlusion_map(
                    image,
                    probabilities,
                    index,
                    payload,
                    args.explanation_output
                )
                explanation = Path(args.explanation_output).name
            except (OSError, ValueError) as error:
                explanation_warning = str(error)

        result = {
            "success": True,
            "prediction": classes[index],
            "confidence": float(probabilities[index]),
            "probabilities": {
                classes[i]: float(probabilities[i])
                for i in range(len(classes))
            },
            "explanation": explanation,
            "explanation_method": "Occlusion sensitivity",
            "model": MODEL_PATH.name
        }
        if explanation_warning:
            result["explanation_warning"] = explanation_warning

        print(json.dumps(result))
    except Exception as error:
        print(json.dumps({
            "success": False,
            "message": str(error)
        }))


if __name__ == "__main__":
    main()
