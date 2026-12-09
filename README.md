# 02_ml_baseline

## Purpose

This branch establishes the first machine learning baseline for the ICU mortality prediction project.

The previous phase focused on **data engineering**: converting raw ICU data into a trusted Silver dataset.

This phase begins the ML workflow by answering:

> Can we build a reproducible model that provides a reasonable starting point?

The goal is not to find the best model yet, but to create a baseline that future experiments can be compared against.

---

## Objectives

This branch:

- Explores the prediction target (`hospital_death`).
- Investigates class imbalance and feature relationships.
- Determines preprocessing requirements.
- Creates a reproducible train/eval/test split.
- Builds a scikit-learn preprocessing pipeline.
- Establishes a baseline model.

---

## Evaluation Strategy

The train/test split should reflect how the model will be used after deployment.

Examples:

- Future patients from the same hospitals → stratified random split.
- Patients from unseen hospitals → hospital-based split.
- Future patients over time → temporal split.

For this project, we assume the model will predict future ICU patients from hospitals represented in the training data. Therefore, a stratified random split is used as the baseline approach.

---

## Preventing Data Leakage

The dataset is divided into:

```

silver/
train.csv
eval.csv
test.csv

```

The training data is used for:

- Preprocessing decisions.
- Model selection.
- Hyperparameter tuning.
- Cross-validation.

The test set remains untouched until final evaluation.

---

## Baseline Model

The baseline uses a complete scikit-learn pipeline:

```

Features
|
|
Missing Value Imputation
|
|
Categorical Encoding
|
|
Random Forest Classifier
|
|
ROC-AUC Evaluation

```

Using a pipeline ensures preprocessing steps are learned only from training data and can later be saved and deployed as a single object.

---

## Model Evaluation

The baseline model uses:

- `RandomForestClassifier`
- Full scikit-learn pipeline
- Cross-validation
- Hyperparameter optimization for metric of interest

The primary metric used for comparing experiments is mean cross-validated ROC-AUC.

---

## Next Steps

Next steps are to instroduce a config and utils file for organizing our code, feature engineering for ML, and experiment tracking using MLFlow.
As more experiments are introduced, tracking which preprocessing choices, features, and models produced the best results becomes increasingly difficult.