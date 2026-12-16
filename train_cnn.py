
import os
import json
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

# ==========================================
# 1. KONFIGURASI
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TRAIN_DIR = os.path.join(BASE_DIR, "preprocessed", "train")
TEST_DIR = os.path.join(BASE_DIR, "preprocessed", "test")

OUTPUT_DIR = os.path.join(BASE_DIR, "hasil_model")
os.makedirs(OUTPUT_DIR, exist_ok=True)

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16
EPOCHS = 20
SEED = 123

print("=" * 45)
print("TRAINING MODEL CNN BRAIN TUMOR")
print("=" * 45)

# ==========================================
# 2. MEMERIKSA FOLDER DATASET
# ==========================================

if not os.path.isdir(TRAIN_DIR):
    raise FileNotFoundError(
        f"Folder train tidak ditemukan: {TRAIN_DIR}"
    )

if not os.path.isdir(TEST_DIR):
    raise FileNotFoundError(
        f"Folder test tidak ditemukan: {TEST_DIR}"
    )

# ==========================================
# 3. MEMUAT DATA TRAIN DAN VALIDASI
# ==========================================

print("\nMemuat dataset training dan validasi...")

train_ds = tf.keras.utils.image_dataset_from_directory(
    TRAIN_DIR,
    validation_split=0.2,
    subset="training",
    seed=SEED,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int"
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    TRAIN_DIR,
    validation_split=0.2,
    subset="validation",
    seed=SEED,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int"
)

# ==========================================
# 4. MEMUAT DATA TEST
# ==========================================

print("\nMemuat dataset testing...")

test_ds = tf.keras.utils.image_dataset_from_directory(
    TEST_DIR,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    shuffle=False,
    label_mode="int"
)

class_names = train_ds.class_names
num_classes = len(class_names)

if test_ds.class_names != class_names:
    raise ValueError(
        "Urutan kelas train dan test tidak sama!"
    )

print("\nKategori tumor:", class_names)
print("Jumlah kelas:", num_classes)

# Menyimpan nama kelas
with open(
    os.path.join(OUTPUT_DIR, "class_names.json"),
    "w"
) as file:
    json.dump(class_names, file)

# ==========================================
# 5. OPTIMASI DATASET
# ==========================================

AUTOTUNE = tf.data.AUTOTUNE

train_ds = train_ds.prefetch(AUTOTUNE)
val_ds = val_ds.prefetch(AUTOTUNE)
test_ds = test_ds.prefetch(AUTOTUNE)

# ==========================================
# 6. MEMBANGUN ARSITEKTUR CNN
# ==========================================

data_augmentation = tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal"),
    tf.keras.layers.RandomRotation(0.05)
])

model = tf.keras.Sequential([

    tf.keras.layers.Input(shape=(224, 224, 3)),

    data_augmentation,

    tf.keras.layers.Rescaling(1.0 / 255),

    # CONVOLUTION BLOCK 1
    tf.keras.layers.Conv2D(
        32, (3, 3), activation="relu"
    ),
    tf.keras.layers.MaxPooling2D((2, 2)),

    # CONVOLUTION BLOCK 2
    tf.keras.layers.Conv2D(
        64, (3, 3), activation="relu"
    ),
    tf.keras.layers.MaxPooling2D((2, 2)),

    # CONVOLUTION BLOCK 3
    tf.keras.layers.Conv2D(
        128, (3, 3), activation="relu"
    ),
    tf.keras.layers.MaxPooling2D((2, 2)),

    # CLASSIFICATION
    tf.keras.layers.Flatten(),

    tf.keras.layers.Dense(
        128, activation="relu"
    ),

    tf.keras.layers.Dropout(0.5),

    tf.keras.layers.Dense(
        num_classes, activation="softmax"
    )
])

model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

print("\nArsitektur model CNN:")
model.summary()

# ==========================================
# 7. CALLBACK TRAINING
# ==========================================

callbacks = [

    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=5,
        restore_best_weights=True
    ),

    tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.5,
        patience=2,
        min_lr=0.00001
    )
]

# ==========================================
# 8. PROSES TRAINING
# ==========================================

print("\nMemulai proses training CNN...")

history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS,
    callbacks=callbacks
)

# ==========================================
# 9. MENYIMPAN MODEL
# ==========================================

model_path = os.path.join(
    OUTPUT_DIR,
    "brain_tumor_cnn.keras"
)

model.save(model_path)

print("\nModel berhasil disimpan:", model_path)

# ==========================================
# 10. EVALUASI DATA TEST
# ==========================================

print("\nMelakukan evaluasi data test...")

test_loss, test_accuracy = model.evaluate(
    test_ds,
    verbose=1
)

print("\nHASIL EVALUASI")
print("=" * 45)

print(f"Test Loss     : {test_loss:.4f}")
print(f"Test Accuracy : {test_accuracy * 100:.2f}%")

# ==========================================
# 11. GRAFIK ACCURACY DAN LOSS
# ==========================================

print("\nMembuat grafik training...")

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Grafik accuracy
axes[0].plot(
    history.history["accuracy"],
    label="Training Accuracy"
)

axes[0].plot(
    history.history["val_accuracy"],
    label="Validation Accuracy"
)

axes[0].set_title("Grafik Accuracy")
axes[0].set_xlabel("Epoch")
axes[0].set_ylabel("Accuracy")
axes[0].legend()
axes[0].grid(True)

# Grafik loss
axes[1].plot(
    history.history["loss"],
    label="Training Loss"
)

axes[1].plot(
    history.history["val_loss"],
    label="Validation Loss"
)

axes[1].set_title("Grafik Loss")
axes[1].set_xlabel("Epoch")
axes[1].set_ylabel("Loss")
axes[1].legend()
axes[1].grid(True)

plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "grafik_training.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

print("Grafik training berhasil disimpan.")

# ==========================================
# 12. PREDIKSI DATA TEST
# ==========================================

print("\nMelakukan prediksi seluruh data test...")

y_true = np.concatenate([
    labels.numpy()
    for _, labels in test_ds
])

prediksi = model.predict(
    test_ds,
    verbose=1
)

y_pred = np.argmax(prediksi, axis=1)

# Memastikan jumlah prediksi sesuai data
if len(y_true) != len(y_pred):
    raise ValueError(
        "Jumlah label asli dan prediksi tidak sama!"
    )

# ==========================================
# 13. CLASSIFICATION REPORT
# ==========================================

print("\nCLASSIFICATION REPORT")
print("=" * 60)

report = classification_report(
    y_true,
    y_pred,
    labels=range(num_classes),
    target_names=class_names,
    zero_division=0
)

print(report)

# Menyimpan classification report
report_path = os.path.join(
    OUTPUT_DIR,
    "classification_report.txt"
)

with open(report_path, "w") as file:
    file.write("CLASSIFICATION REPORT BRAIN TUMOR CNN\n")
    file.write("=" * 50 + "\n")
    file.write(report)

print("Classification report berhasil disimpan.")

# ==========================================
# 14. CONFUSION MATRIX
# ==========================================

print("\nMembuat confusion matrix...")

cm = confusion_matrix(
    y_true,
    y_pred,
    labels=range(num_classes)
)

fig, ax = plt.subplots(figsize=(9, 7))

disp = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=class_names
)

disp.plot(
    cmap="Blues",
    ax=ax,
    xticks_rotation=45,
    values_format="d",
    colorbar=True
)

plt.title(
    "Confusion Matrix Brain Tumor CNN",
    fontsize=14,
    pad=15
)

plt.xlabel("Predicted Label")
plt.ylabel("True Label")

plt.tight_layout()

# Menyimpan confusion matrix
cm_path = os.path.join(
    OUTPUT_DIR,
    "confusion_matrix.png"
)

plt.savefig(
    cm_path,
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

print("Confusion matrix berhasil disimpan:", cm_path)

# ==========================================
# 15. RINGKASAN AKHIR
# ==========================================

print("\n" + "=" * 50)
print("PROSES TRAINING DAN EVALUASI SELESAI")
print("=" * 50)

print(f"Total gambar test : {len(y_true)}")
print(f"Test Accuracy    : {test_accuracy * 100:.2f}%")
print(f"Test Loss        : {test_loss:.4f}")

print("\nFILE HASIL:")
print("- brain_tumor_cnn.keras")
print("- class_names.json")
print("- grafik_training.png")
print("- classification_report.txt")
print("- confusion_matrix.png")

print("\nLokasi hasil:", OUTPUT_DIR)

print("=" * 50)
