
# Brain Tumor Classification Using CNN and SQL

## Description

This project implements a Convolutional Neural Network (CNN)
to classify brain MRI images into four categories:

- Glioma
- Meningioma
- No Tumor
- Pituitary

The project also uses MySQL for image metadata management
and dataset analysis.

## Main Features

1. Dataset duplicate detection using SHA-256.
2. Dataset splitting into training, validation, and testing.
3. MRI image preprocessing.
4. Image metadata generation.
5. MySQL database integration.
6. Dataset visualization.
7. CNN model training.
8. Model evaluation.

## Dataset Structure

The original dataset should have this structure:

brain-tumor-project/
|
|-- train/
|   |-- glioma/
|   |-- meningioma/
|   |-- notumor/
|   |-- pituitary/
|
|-- test/
|   |-- glioma/
|   |-- meningioma/
|   |-- notumor/
|   |-- pituitary/

## Installation

Install the required libraries:

pip install -r requirements.txt

## Execution Steps

1. Dataset audit:

python prepare_dataset.py

2. Generate metadata:

python generate_metadata.py

3. Image preprocessing:

python preprocessing.py

4. Create MySQL database:

python create_database.py

5. Import metadata:

python import_metadata.py

6. Check database connection:

python database_connection.py

7. Dataset SQL analysis:

python analysis_dataset.py

8. Generate visualizations:

python visualisasi_dataset.py

9. Train CNN model:

python train_cnn.py

## Model Evaluation

The model is evaluated using:

- Accuracy
- Precision
- Recall
- F1-score
- ROC-AUC
- Confusion Matrix

## Output

The project generates:

- Dataset audit report
- Dataset metadata
- Dataset visualizations
- CNN trained model
- Training history
- Classification report
- Confusion matrix
- ROC curve

## Limitations

The SHA-256 method detects exact duplicate files,
but does not detect all visually similar images.

Patient-level separation should be considered
when patient identity information is available.

This project is an academic classification experiment
and is not a clinically validated diagnostic system.
