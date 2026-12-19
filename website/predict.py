
import os
import json
import argparse
import numpy as np

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"

from PIL import Image
import tensorflow as tf


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(PROJECT_ROOT, "hasil_model")

# Sesuaikan dengan preprocessing saat training.
# True jika training menggunakan normalisasi pixel /255.
NORMALIZE_IMAGE = True


def find_model():
    preferred_names = [
        "brain_tumor_cnn.keras",
        "efficientnetb0_finetuned_best.keras",
        "resnet50_finetuned_best.keras",
        "best_model.keras",
        "model.keras",
        "cnn_model.keras"
    ]

    for name in preferred_names:
        path = os.path.join(MODEL_DIR, name)
        if os.path.isfile(path):
            return path

    candidates = []

    for root, _, files in os.walk(MODEL_DIR):
        for filename in files:
            if filename.lower().endswith(".keras"):
                candidates.append(os.path.join(root, filename))

    if candidates:
        return candidates[0]

    raise FileNotFoundError(
        "Model .keras tidak ditemukan di folder hasil_model."
    )


def load_classes():
    path = os.path.join(MODEL_DIR, "class_names.json")

    if not os.path.isfile(path):
        return ["glioma", "meningioma", "notumor", "pituitary"]

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, list):
        return [str(item) for item in data]

    if isinstance(data, dict):
        if "class_names" in data:
            return [str(item) for item in data["class_names"]]

        try:
            return [
                str(data[key])
                for key in sorted(data, key=lambda x: int(x))
            ]
        except (ValueError, TypeError):
            pass

    raise ValueError("Format class_names.json tidak dikenali.")


def prepare_image(image_path, model):
    shape = model.input_shape

    if isinstance(shape, list):
        shape = shape[0]

    height = shape[1] or 224
    width = shape[2] or 224

    image = Image.open(image_path).convert("RGB")
    image = image.resize((width, height))

    array = np.asarray(image, dtype=np.float32)

    if NORMALIZE_IMAGE:
        array = array / 255.0

    return np.expand_dims(array, axis=0)


def find_last_conv_layer(container):
    for layer in reversed(container.layers):
        if isinstance(layer, tf.keras.layers.Conv2D):
            return layer
        if isinstance(layer, tf.keras.Model):
            nested_layer = find_last_conv_layer(layer)
            if nested_layer is not None:
                return nested_layer
    return None


def make_gradcam(model, image_array, class_index, image_path, output_path):
    conv_layer = find_last_conv_layer(model)
    if conv_layer is None:
        raise ValueError("Lapisan konvolusi untuk Grad-CAM tidak ditemukan.")

    with Image.open(image_path) as source:
        original = source.convert("RGBA")

    grad_model = tf.keras.Model(
        model.inputs,
        [conv_layer.output, model.output]
    )
    with tf.GradientTape() as tape:
        conv_output, predictions = grad_model(image_array)
        class_channel = predictions[:, class_index]

    gradients = tape.gradient(class_channel, conv_output)
    if gradients is None:
        raise ValueError("Gradien Grad-CAM tidak tersedia untuk model ini.")

    weights = tf.reduce_mean(gradients, axis=(0, 1, 2))
    heatmap = tf.reduce_sum(conv_output[0] * weights, axis=-1)
    heatmap = tf.maximum(heatmap, 0)
    maximum = tf.reduce_max(heatmap)
    if float(maximum) <= 0:
        raise ValueError("Model tidak menghasilkan area aktif untuk Grad-CAM.")

    heatmap = heatmap / maximum
    heatmap = tf.image.resize(
        heatmap[..., tf.newaxis],
        (original.height, original.width),
        method="bilinear"
    )
    heat = np.asarray(tf.squeeze(heatmap), dtype=np.float32)

    overlay = np.zeros((heat.shape[0], heat.shape[1], 4), dtype=np.uint8)
    overlay[:, :, 0] = 255
    overlay[:, :, 1] = np.uint8(220 * (1.0 - heat))
    overlay[:, :, 2] = 20
    overlay[:, :, 3] = np.uint8(165 * heat)

    heat_layer = Image.fromarray(overlay, mode="RGBA")
    Image.alpha_composite(original, heat_layer).convert("RGB").save(output_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--gradcam-output")
    args = parser.parse_args()

    try:
        if not os.path.isfile(args.image):
            raise FileNotFoundError("File gambar tidak ditemukan.")

        model_path = find_model()
        classes = load_classes()

        model = tf.keras.models.load_model(
            model_path,
            compile=False
        )

        image_array = prepare_image(args.image, model)

        prediction = model.predict(
            image_array,
            verbose=0
        )

        probabilities = np.asarray(prediction[0]).flatten()

        if len(probabilities) != len(classes):
            raise ValueError(
                "Jumlah output model tidak sama dengan jumlah kelas."
            )

        # Jika model menghasilkan logits, ubah menjadi probabilitas.
        if (
            np.any(probabilities < 0)
            or np.any(probabilities > 1)
            or not np.isclose(np.sum(probabilities), 1.0, atol=0.01)
        ):
            exp_values = np.exp(
                probabilities - np.max(probabilities)
            )
            probabilities = exp_values / np.sum(exp_values)

        index = int(np.argmax(probabilities))
        explanation = None
        explanation_warning = None

        if args.gradcam_output:
            try:
                make_gradcam(
                    model,
                    image_array,
                    index,
                    args.image,
                    args.gradcam_output
                )
                explanation = os.path.basename(args.gradcam_output)
            except Exception as error:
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
            "explanation_method": "Grad-CAM",
            "model": os.path.basename(model_path)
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
