# Brain Tumor Classification Using CNN and SQL-Based Dataset Management

## 1. Project Overview

This project focuses on brain tumor classification using Magnetic Resonance Imaging (MRI) images through a Deep Learning approach, specifically Convolutional Neural Network (CNN).

The system is designed to process MRI image datasets, perform image preprocessing, train a CNN classification model, and evaluate its performance in classifying brain MRI images into four categories:

- Glioma
- Meningioma
- No Tumor
- Pituitary

In addition to image classification, this project implements SQL-based database management to organize and analyze image dataset metadata. The metadata includes image identifiers, filenames, labels, image dimensions, file formats, dataset splits, file locations, and file sizes.

## 2. Project Objectives

The main objectives of this project are:

- To process and prepare brain MRI image datasets for Deep Learning.
- To implement a CNN model for brain tumor image classification.
- To manage image metadata using a MySQL relational database.
- To analyze dataset distribution based on tumor categories and training/testing partitions.
- To evaluate model performance using accuracy, loss, precision, recall, F1-score, and confusion matrix.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| TensorFlow / Keras | CNN model development and training |
| MySQL | Dataset metadata storage and management |
| XAMPP | Local MySQL database environment |
| NumPy | Numerical data processing |
| Pandas / CSV / JSON | Dataset metadata management |
| Pillow (PIL) | MRI image processing |
| Matplotlib | Data visualization |
| Scikit-learn | Model evaluation |

## 4. Dataset Categories

The dataset consists of four image categories:

1. **Glioma** – MRI images labeled as glioma.
2. **Meningioma** – MRI images labeled as meningioma.
3. **No Tumor** – MRI images labeled as having no tumor.
4. **Pituitary** – MRI images labeled as pituitary tumor.

The dataset is organized into two main partitions:

- `train` – Used for model training and validation.
- `test` – Used for evaluating model performance.

Note: The original MRI dataset is not included in this repository because of its storage requirements. Users must prepare the dataset separately using the directory structure described in this documentation.

## 5. System Workflow

The project consists of several processing stages:

### A. Dataset Preparation

Preparing and organizing MRI images based on their respective categories and dataset partitions.

### B. Metadata Generation

The `generate_metadata.py` script extracts image information, including:

- Image ID
- Filename
- Label
- Dataset split
- Image category
- Image format
- Image width and height
- Color mode
- Relative file path
- File size

The generated metadata is stored in CSV and JSON formats.

### C. Image Preprocessing

The `preprocessing.py` script performs image preprocessing by:

- Converting images into RGB format.
- Resizing images to 224 × 224 pixels.
- Saving processed images into the `preprocessed` directory.

### D. SQL Database Management

MySQL is used to store and manage structured metadata about the MRI image dataset.

The database configuration is:

- Database name: `brain_tumor_db`
- Table name: `images`

SQL database management supports structured dataset analysis, such as:

- Counting the total number of images.
- Counting images based on tumor categories.
- Comparing training and testing data.
- Analyzing image distribution by category and dataset partition.

The metadata records must be imported into the `images` table before running SQL-based dataset analysis.

### E. CNN Model Training

The `train_cnn.py` script implements a Convolutional Neural Network model using TensorFlow and Keras.

The model includes:

- Image augmentation.
- Image normalization.
- Convolutional layers.
- Max pooling layers.
- Flatten layer.
- Dense layer.
- Dropout layer.
- Softmax output layer.

The model is trained using the training dataset, with a validation subset for monitoring the learning process.

### F. Model Evaluation

The trained model is evaluated using the testing dataset.

Evaluation outputs include:

- Accuracy
- Loss
- Precision
- Recall
- F1-score
- Classification Report
- Confusion Matrix
- Training and Validation Accuracy Graph
- Training and Validation Loss Graph

## 6. Project Structure

```text
brain-tumor-project/
│
├── metadata/
│   ├── metadata.csv
│   └── metadata.json
│
├── hasil_model/
│   ├── class_names.json
│   ├── classification_report.txt
│   ├── confusion_matrix.png
│   └── grafik_training.png
│
├── visualisasi/
│   └── semua_grafik.png
│
├── analysis_dataset.py
├── create_database.py
├── database_connection.py
├── generate_metadata.py
├── preprocessing.py
├── train_cnn.py
├── visualisasi_dataset.py
└── README.md
```

The original dataset and preprocessed images are stored locally and are not included in this repository.

## 7. Installation and Requirements

Install Python and the required libraries:

```bash
pip install tensorflow numpy matplotlib scikit-learn pillow mysql-connector-python
```

Install and configure XAMPP to run the local MySQL database server.

## 8. How to Run the Project

### Step 1 – Prepare the Dataset

Prepare the dataset using this directory structure:

```text
brain-tumor-project/
├── train/
│   ├── glioma/
│   ├── meningioma/
│   ├── notumor/
│   └── pituitary/
│
└── test/
    ├── glioma/
    ├── meningioma/
    ├── notumor/
    └── pituitary/
```

### Step 2 – Generate Dataset Metadata

```bash
python generate_metadata.py
```

### Step 3 – Preprocess Images

```bash
python preprocessing.py
```

### Step 4 – Create MySQL Database

Start MySQL through XAMPP, then execute:

```bash
python create_database.py
```

Import the generated metadata records into the MySQL `images` table before performing SQL-based analysis.

### Step 5 – Train the CNN Model

```bash
python train_cnn.py
```

### Step 6 – Analyze Dataset Using SQL

After the metadata records have been imported:

```bash
python analysis_dataset.py
```

## 9. Expected Outputs

The project generates several outputs:

- Dataset metadata in CSV and JSON formats.
- Preprocessed MRI images.
- Trained CNN model.
- Training and validation accuracy/loss graphs.
- Classification report.
- Confusion matrix.
- SQL-based dataset analysis results.

## 10. Project Limitations

This project is developed for educational and research purposes. The classification model is an experimental system based on the available MRI dataset and has not been established as a clinically validated diagnostic tool.

The classification results should not be used as a substitute for professional medical diagnosis.

## 11. Repository

GitHub Repository:

https://github.com/KeisaAushafa/brain-tumor-project

---

**Brain Tumor Classification Using CNN and SQL-Based Dataset Management**
