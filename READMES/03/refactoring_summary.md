# Project Refactoring Summary

This document summarizes the key structural improvements made to transition the codebase from ad-hoc notebook experiments into a modular, reproducible machine learning pipeline.

---

## 1. Package Initialization & DRY Imports (`__init__.py`, `config.py`, `utils.py`)

Previously, constants (file paths, target column, excluded columns, random seeds) and helper functions (loading splits, evaluating models) were duplicated across scripts and notebooks.

### What Changed
* **Added `train_model/__init__.py`:** Turned `train_model/` into a proper Python package so notebooks located in `notebooks/` (or scripts elsewhere in the repo) can cleanly import shared modules without fragile relative path hacks.
* **Relative imports inside the package:** Updated internal imports (e.g., `from .config import EXCLUDED_COLS, TARGET_COL` in `utils.py`) so modules resolve correctly whether run as part of a package or imported from a notebook.
* **Centralized `config.py` and `utils.py`:** Shared paths, target definitions, excluded columns, and data-loading/evaluation helpers now live in one place.

### Why It Matters (Keeping Code DRY)
* **Single source of truth:** Updating a path, random state, or excluded column list in `config.py` propagates everywhere automatically—preventing silent drift between scripts and notebooks.
* **Consistent evaluation & loading:** Reusing `load_split()` and `evaluate_split()` guarantees that baseline models, Random Forest, and XGBoost are always compared on identical splits and metrics.

---

## 2. Prototyping & Feature Engineering in Notebooks

Notebooks are ideal for rapid exploration and sanity-checking transformations before committing them to production scripts.

### What Changed
* **Custom scikit-learn transformer (`NonMissingCount`):** Built and tested domain-specific features to count non-missing laboratory and vital sign measurements per patient row.
  * Followed scikit-learn conventions (`BaseEstimator`, `TransformerMixin`, `fit`, `transform`, `check_is_fitted`, and `get_feature_names_out` returning a NumPy array).
  * Removed redundant column arguments inside the transformer since `ColumnTransformer` already slices the DataFrame per branch independently.
* **Verified transformed outputs:** Checked the resulting matrix and new count columns (`labs__labs_non_missing_count`, `vitals__vitals_non_missing_count`) using `set_output(transform="pandas")` (or dense sampling when `OneHotEncoder(sparse_output=True)` is used) to confirm no data leakage or unexpected shapes.
* **Upgraded model & search space:** Prototyped `XGBClassifier` (`tree_method="hist"`, `objective="binary:logistic"`) with a `RandomizedSearchCV` parameter distribution (`loguniform` for `learning_rate`, `randint` for tree depth/estimators, and `uniform(loc, scale)` for `subsample` and `colsample_bytree`).

---

## 3. Graduating Stable Logic to Dedicated `.py` Scripts & Logging

Once the custom preprocessing, XGBoost pipeline, and hyperparameter search were validated in the notebook, the stable logic was moved into a standalone training script.

### Notebook-to-Script Workflow
1. **Explore & verify in `notebooks/`:** Prototype features, inspect transformed DataFrames, and confirm model behavior quickly.
2. **Promote to `.py`:** Move verified logic into a clean script with clear functions and a `main()` entrypoint.
3. **Avoid duplicate work:** Reuse `config.py` and `utils.py` inside the script rather than copy-pasting notebook cells.

### Logging for Observability
The training script uses Python's `logging` module (with timestamps and severity levels) instead of relying solely on scattered `print()` statements:
* **Pipeline visibility:** Tracks data loading, row/feature counts, cross-validation scores, best hyperparameters, and model save paths.
* **Performance tracking:** Records `ROC-AUC`, `PR-AUC`, and split-level metrics for both `train.csv` and `eval.csv` so overfitting is easy to spot in logs.
* **Easier debugging:** Persisting logs to console (or a log file) creates an audit trail of how each run behaved without having to re-execute the script.

---

## Next Steps

1. **Experiment Tracking with MLflow:** Log parameters, CV scores, train/eval metrics, and serialized model artifacts for every run to compare models systematically.
2. **Hyperparameter Optimization with Optuna:** Replace `RandomizedSearchCV` with Optuna to guide hyperparameter searches using prior trial results.
3. **Dedicated Feature Engineering Module (`features.py`):** Extract `NonMissingCount`, cleaning transformers, and `ColumnTransformer` / `Pipeline` builders out of the training script into a dedicated module so they can be shared cleanly across future models.