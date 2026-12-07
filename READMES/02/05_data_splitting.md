# 📊 Data Splitting & Pipeline Architecture

This document explains the methodology behind our dataset splitting process (`split_data.py`), why we divide our curated Silver dataset (`icu_data.csv`) into distinct subsets before any model training or preprocessing occurs, and how different splitting strategies impact machine learning performance.

---

## 🎯 Overview of Our Split Strategy

In this pipeline, we split the curated Silver dataset (`data/silver/icu_data.csv`) into three distinct datasets using a **70% / 15% / 15%** ratio, stratified by our target variable (`hospital_death`):

* **`train.csv` (70%):** Used to fit and train the machine learning models.
* **`eval.csv` (15%):** Used during development to tune hyperparameters, select features, and compare different model architectures.
* **`test.csv` (15%):** Held out completely until the very end to provide an unbiased evaluation of the final model's real-world performance.

### Why Stratification?
Because medical outcomes like `hospital_death` are often imbalanced, we use `stratify=df[TARGET]`. This guarantees that the exact same proportion of positive and negative cases is preserved across the train, evaluation, and test sets.

---

## 🧠 Why Do We Need Train, Eval, and Test Sets?

If you evaluate a model on the same data it learned from, it can simply memorize the answers (overfitting) rather than learning generalizable patterns. Separating the data solves this by assigning strict roles to each subset:

| Dataset | Percentage | Purpose | Analogy |
| :--- | :---: | :--- | :--- |
| **Training Set** (`train.csv`) | **70%** | The model learns underlying patterns, weights, and relationships from this data. | **Studying** from textbooks and practice problems. |
| **Evaluation Set** (`eval.csv`) | **15%** | Used repeatedly to check performance, adjust hyperparameters, and make architectural decisions. | **Practice Exams** used to see what you need to study more. |
| **Test Set** (`test.csv`) | **15%** | Touched **only once** at the end of the project to measure true generalization on unseen data. | **The Final Exam**—you only take it once, and it determines your final grade. |

---

## 🛡️ Why Split *Before* Preprocessing and Training?

Splitting the data immediately after basic data curation (at the Silver layer)—**before** imputation, scaling, feature engineering, or model training—is one of the most critical rules in machine learning. Doing so prevents two major pitfalls:

### 1. Preventing Data Leakage
**Data leakage** happens when information from outside the training dataset is accidentally used to create the model. 
* **Example:** If you fill in missing values (e.g., calculating the mean age or blood pressure) or scale features (`StandardScaler`) across the *entire* dataset before splitting, the training set now contains statistical information derived from the evaluation and test sets.
* **The Fix:** By splitting first, all preprocessing transformations (imputers, scalers, encoders) are **fit strictly on `train.csv`**, and then applied to `eval.csv` and `test.csv`.

### 2. Preventing Evaluation Bias
If you repeatedly tweak your model based on test set scores, you eventually overfit to the test set itself—meaning your human decisions "leaked" into the evaluation. Keeping `test.csv` locked away while iterating on `eval.csv` ensures your final metrics remain honest and unbiased.

---

## ⚠️ Choosing the Right Splitting Strategy

**How** you split your data is just as important as the split ratio itself. A split should always mirror how the model will be used in production. Depending on the structure of your data, different strategies are required:

### 1. Stratified Random Split *(Current Approach)*
* **How it works:** Randomly shuffles rows while maintaining class balance (`hospital_death`).
* **When to use it:** When each row represents a completely independent observation (e.g., one unique ICU stay per patient) and time order does not affect the outcome.

### 2. Group-Aware Splits (`GroupShuffleSplit` / `GroupKFold`)
* **How it works:** Ensures that all records belonging to a specific group (such as a `patient_id` or `hospital_id`) stay together in the **same** split.
* **When to use it:** If a single patient has multiple ICU visits in the dataset, a random split might put Visit #1 in `train.csv` and Visit #2 in `test.csv`. The model could memorize patient-specific traits rather than general clinical patterns. If your goal is to predict outcomes for **new, unseen patients**, a patient in `train.csv` must *never* appear in `eval.csv` or `test.csv`.

### 3. Temporal / Time-Based Splits
* **How it works:** Splits data chronologically (e.g., training on records from 2020–2022, evaluating on early 2023, and testing on late 2023).
* **When to use it:** When data evolves over time (concept drift). In healthcare, treatment protocols, demographics, and disease variants change. A temporal split tests whether a model trained on past data can accurately predict future outcomes.

---

## 🚀 Usage

To generate the splits from the Silver dataset, run:

```bash
python src/split_data.py
```

This will output `train.csv`, `eval.csv`, and `test.csv` directly into `data/silver/` with reproducible results controlled by `RANDOM_STATE = 42`.