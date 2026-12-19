
import json
import os
import random

import numpy as np
import tensorflow as tf

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
    precision_recall_fscore_support,
    roc_auc_score,
    roc_curve,
    auc
)

from sklearn.preprocessing import label_binarize

from config import (
    PREPROCESSED_DIR,
    MODEL_DIR,
    IMAGE_SIZE,
    BATCH_SIZE,
    EPOCHS,
    RANDOM_SEED
)


def set_reproducibility():

    os.environ["PYTHONHASHSEED"] = str(RANDOM_SEED)

    random.seed(RANDOM_SEED)

    np.random.seed(RANDOM_SEED)

    tf.keras.utils.set_random_seed(RANDOM_SEED)


def load_split(split_name, shuffle):

    folder = PREPROCESSED_DIR / split_name

    if not folder.exists():
        raise FileNotFoundError(
            f"Folder {folder} tidak ditemukan."
        )

    dataset = tf.keras.utils.image_dataset_from_directory(
        folder,
        image_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        label_mode="int",
        shuffle=shuffle,
        seed=RANDOM_SEED if shuffle else None
    )

    return dataset


def build_model(number_of_classes):

    augmentation = tf.keras.Sequential([

        tf.keras.layers.RandomFlip(
            "horizontal"
        ),

        tf.keras.layers.RandomRotation(
            0.04
        ),

        tf.keras.layers.RandomZoom(
            0.08
        )

    ], name="data_augmentation")

    inputs = tf.keras.Input(
        shape=(
            IMAGE_SIZE[0],
            IMAGE_SIZE[1],
            3
        )
    )

    x = augmentation(inputs)

    x = tf.keras.layers.Rescaling(
        1.0 / 255
    )(x)

    # Convolution Block 1

    for filters in (32, 64, 128):

        x = tf.keras.layers.Conv2D(
            filters,
            3,
            padding="same",
            use_bias=False
        )(x)

        x = tf.keras.layers.BatchNormalization()(x)

        x = tf.keras.layers.Activation(
            "relu"
        )(x)

        x = tf.keras.layers.MaxPooling2D()(x)

    # Convolution Block 2

    x = tf.keras.layers.Conv2D(
        256,
        3,
        padding="same",
        use_bias=False
    )(x)

    x = tf.keras.layers.BatchNormalization()(x)

    x = tf.keras.layers.Activation(
        "relu"
    )(x)

    x = tf.keras.layers.GlobalAveragePooling2D()(x)

    x = tf.keras.layers.Dense(
        128,
        activation="relu"
    )(x)

    x = tf.keras.layers.Dropout(
        0.45
    )(x)

    outputs = tf.keras.layers.Dense(
        number_of_classes,
        activation="softmax"
    )(x)

    model = tf.keras.Model(
        inputs,
        outputs,
        name="brain_tumor_cnn"
    )

    model.compile(

        optimizer=tf.keras.optimizers.Adam(
            learning_rate=0.001
        ),

        loss="sparse_categorical_crossentropy",

        metrics=["accuracy"]

    )

    return model


def main():

    set_reproducibility()

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Memuat dataset

    train_ds = load_split(
        "train",
        shuffle=True
    )

    val_ds = load_split(
        "val",
        shuffle=False
    )

    test_ds = load_split(
        "test",
        shuffle=False
    )

    class_names = train_ds.class_names

    if (
        val_ds.class_names != class_names
        or test_ds.class_names != class_names
    ):
        raise ValueError(
            "Urutan kelas pada dataset tidak sama."
        )

    # Simpan nama kelas

    with open(
        MODEL_DIR / "class_names.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            class_names,
            file,
            indent=2
        )

    autotune = tf.data.AUTOTUNE

    train_ds = train_ds.prefetch(autotune)
    val_ds = val_ds.prefetch(autotune)
    test_ds = test_ds.prefetch(autotune)

    # Membangun model

    model = build_model(
        len(class_names)
    )

    with open(
        MODEL_DIR / "model_summary.txt",
        "w",
        encoding="utf-8"
    ) as file:

        model.summary(
            print_fn=lambda line:
            file.write(line + "\n")
        )

    # Callback

    callbacks = [

        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=6,
            restore_best_weights=True
        ),

        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=2,
            min_lr=0.000001
        ),

        tf.keras.callbacks.CSVLogger(
            str(
                MODEL_DIR / "training_log.csv"
            )
        )

    ]

    # Training

    print("Memulai training CNN...")

    history = model.fit(

        train_ds,

        validation_data=val_ds,

        epochs=EPOCHS,

        callbacks=callbacks,

        verbose=1

    )

    # Menyimpan model

    model_path = (
        MODEL_DIR /
        "brain_tumor_cnn.keras"
    )

    model.save(model_path)

    # Grafik training dan validation

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(12, 5)
    )

    axes[0].plot(
        history.history["accuracy"],
        label="Training"
    )

    axes[0].plot(
        history.history["val_accuracy"],
        label="Validation"
    )

    axes[0].set_title(
        "Training and Validation Accuracy"
    )

    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Accuracy")

    axes[0].legend()
    axes[0].grid(alpha=0.25)

    axes[1].plot(
        history.history["loss"],
        label="Training"
    )

    axes[1].plot(
        history.history["val_loss"],
        label="Validation"
    )

    axes[1].set_title(
        "Training and Validation Loss"
    )

    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Loss")

    axes[1].legend()
    axes[1].grid(alpha=0.25)

    fig.tight_layout()

    fig.savefig(
        MODEL_DIR / "grafik_training.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    for metric, title, filename in (
        ("accuracy", "Training and Validation Accuracy", "grafik_training_accuracy.png"),
        ("loss", "Training and Validation Loss", "grafik_training_loss.png")
    ):
        fig, axis = plt.subplots(figsize=(7, 4.5))
        axis.plot(history.history[metric], label="Training")
        axis.plot(history.history[f"val_{metric}"], label="Validation")
        axis.set_title(title)
        axis.set_xlabel("Epoch")
        axis.set_ylabel(metric.capitalize())
        axis.legend()
        axis.grid(alpha=0.25)
        fig.tight_layout()
        fig.savefig(
            MODEL_DIR / filename,
            dpi=300,
            bbox_inches="tight"
        )
        plt.close(fig)

    # Evaluasi data test

    print("Melakukan evaluasi data test...")

    test_loss, test_accuracy = model.evaluate(
        test_ds,
        verbose=1
    )

    y_true = np.concatenate([
        labels.numpy()
        for _, labels in test_ds
    ])

    probabilities = model.predict(
        test_ds,
        verbose=1
    )

    y_pred = np.argmax(
        probabilities,
        axis=1
    )

    # Classification report

    report = classification_report(

        y_true,

        y_pred,

        labels=np.arange(len(class_names)),

        target_names=class_names,

        digits=4,

        zero_division=0

    )

    with open(
        MODEL_DIR / "classification_report.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(report)

    # Confusion matrix

    cm = confusion_matrix(
        y_true,
        y_pred,
        labels=np.arange(len(class_names))
    )

    fig, ax = plt.subplots(
        figsize=(8, 7)
    )

    ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=class_names
    ).plot(
        ax=ax,
        cmap="Blues",
        values_format="d",
        xticks_rotation=35
    )

    ax.set_title(
        "Confusion Matrix - Brain Tumor CNN"
    )

    fig.tight_layout()

    fig.savefig(
        MODEL_DIR / "confusion_matrix.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    # Normalized confusion matrix

    cm_normalized = confusion_matrix(
        y_true,
        y_pred,
        labels=np.arange(len(class_names)),
        normalize="true"
    )

    fig, ax = plt.subplots(
        figsize=(8, 7)
    )

    ConfusionMatrixDisplay(
        confusion_matrix=cm_normalized,
        display_labels=class_names
    ).plot(
        ax=ax,
        cmap="Blues",
        values_format=".2f",
        xticks_rotation=35
    )

    ax.set_title(
        "Normalized Confusion Matrix"
    )

    fig.tight_layout()

    fig.savefig(
        MODEL_DIR / "confusion_matrix_normalized.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    # Precision, Recall, F1

    precision, recall, f1, _ = (
        precision_recall_fscore_support(
            y_true,
            y_pred,
            average="macro",
            zero_division=0
        )
    )

    metrics = {

        "test_loss": float(test_loss),

        "accuracy": float(
            accuracy_score(y_true, y_pred)
        ),

        "macro_precision": float(precision),

        "macro_recall": float(recall),

        "macro_f1": float(f1),

        "test_samples": int(len(y_true)),

        "class_names": class_names

    }

    # ROC AUC

    try:

        y_true_binary = label_binarize(
            y_true,
            classes=np.arange(len(class_names))
        )

        metrics["macro_roc_auc_ovr"] = float(
            roc_auc_score(
                y_true_binary,
                probabilities,
                average="macro"
            )
        )

        fig, ax = plt.subplots(
            figsize=(8, 6)
        )

        for index, class_name in enumerate(class_names):

            fpr, tpr, _ = roc_curve(
                y_true_binary[:, index],
                probabilities[:, index]
            )

            ax.plot(
                fpr,
                tpr,
                label=(
                    f"{class_name} "
                    f"(AUC={auc(fpr, tpr):.3f})"
                )
            )

        ax.plot(
            [0, 1],
            [0, 1],
            linestyle="--",
            label="Random"
        )

        ax.set_title("ROC Curve One-vs-Rest")

        ax.set_xlabel("False Positive Rate")
        ax.set_ylabel("True Positive Rate")

        ax.legend()
        ax.grid(alpha=0.25)

        fig.tight_layout()

        fig.savefig(
            MODEL_DIR / "roc_curve.png",
            dpi=300,
            bbox_inches="tight"
        )

        plt.close(fig)

    except ValueError as error:

        metrics["macro_roc_auc_ovr"] = None

        metrics["roc_auc_note"] = str(error)

    # Simpan hasil evaluasi

    with open(
        MODEL_DIR / "metrics.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metrics,
            file,
            indent=2
        )

    print("\nHASIL EVALUASI")

    print(
        json.dumps(
            metrics,
            indent=2
        )
    )

    print("\nCLASSIFICATION REPORT")

    print(report)

    print("Model tersimpan:", model_path)

    print("Hasil tersimpan:", MODEL_DIR)


if __name__ == "__main__":
    main()
