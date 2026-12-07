# Baseline Model: Logistic Regression

This README explains how the baseline model for predicting `hospital_death` is trained and evaluated, along with key refactoring notes as the codebase grows.

## Why Start with a Simple Baseline?

Before building complex models (such as gradient boosted trees or neural networks), a simple **Logistic Regression** baseline gives us:

- **A benchmark to beat:** Any more complex model must meaningfully outperform this baseline on `eval.csv` to justify extra complexity and training/maintenance cost.
- **An end-to-end pipeline check:** Verifies that data loading, column filtering, preprocessing, model fitting, evaluation, and artifact saving (`models/baseline_logreg.joblib`) work together cleanly.
- **Fast iteration:** Trains quickly so we can spot data issues, unexpected feature behavior, or leakage early without waiting on heavy models.

---

## How the Baseline Pipeline Works

1. **Load `train.csv` and `eval.csv`:** Reads the Silver splits from `data/silver/`. `test.csv` stays untouched until final model selection.
2. **Drop excluded columns:** Removes `EXCLUDED_COLUMNS` (`hospital_death`, IDs like `encounter_id`, `patient_id`, `hospital_id`, `readmission_status`, and `apache_4a_*_death_prob` scores) so the model does not rely on identifiers, leakage-prone fields, or pre-existing mortality probabilities.
3. **Preprocess inside a `Pipeline`:**
   - **Numeric features:** Impute missing values with the median (`SimpleImputer(strategy="median")`) and scale with `StandardScaler`.
   - **Categorical features:** Impute missing values with the most frequent category (`SimpleImputer(strategy="most_frequent")`) and one-hot encode with `OneHotEncoder(handle_unknown="ignore")`.
   - Fitting transformers inside the `Pipeline` ensures statistics are learned **only** from `train.csv` and then applied to `eval.csv`.
4. **Train & evaluate:** Fits `LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)` on the training split and evaluates on `eval.csv` using **ROC-AUC**, **PR-AUC**, and a classification report.

---

## Refactoring Notes for Next Iterations

### 1. Extract Shared Constants and Helpers into `config.py` and `utils.py`

`split.py` and the baseline training script now duplicate shared constants and helper logic—such as `PROJECT_ROOT`, `SILVER_DIR`, `TARGET`, `RANDOM_STATE`, and data-loading/saving routines.

- **`config.py`:** Centralize paths (`PROJECT_ROOT`, `SILVER_DIR`, `MODELS_DIR`, data paths), `TARGET`, `RANDOM_STATE`, and `EXCLUDED_COLUMNS` in one place so scripts cannot drift out of sync.
- **`utils.py`:** Move reusable helpers (such as loading splits, saving artifacts, or configuring logging) into shared functions so every script behaves consistently.

### 2. Be Explicit About Variable Meanings Instead of Inferring from a Dictionary File

Currently, feature lists are inferred dynamically from `WiDS Datathon 2020 Dictionary.csv`—and already require a manual override (`bmi` is mislabeled in the dictionary and must be moved from categorical to numerical).

Relying on external dictionary inference is fragile because:
- Upstream dictionary files can contain mislabeled types, naming mismatches, or unexpected updates.
- Numeric codes or flags in medical datasets (such as binary indicators or coded categories) can easily be misclassified if you only filter by raw dictionary labels.

Instead, **explicitly define** your feature lists (or schema mapping) in code/config so every variable's meaning and intended preprocessing type (`numerical` vs. `categorical`) is clear, version-controlled, and easy to audit.