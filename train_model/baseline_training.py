import logging
from pathlib import Path

import joblib
import pandas as pd
from scipy.stats import randint
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    average_precision_score,
    classification_report,
    confusion_matrix,
    roc_auc_score,
)
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------
# Paths & Constants
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"
SILVER_DIR = PROJECT_ROOT / "data" / "silver"
MODELS_DIR = PROJECT_ROOT / "models"

DICTIONARY_PATH = BRONZE_DIR / "WiDS Datathon 2020 Dictionary.csv"
TRAIN_PATH = SILVER_DIR / "train.csv"
EVAL_PATH = SILVER_DIR / "eval.csv"
MODEL_OUT_PATH = MODELS_DIR / "rf_tuned.joblib"

TARGET_COL = "hospital_death"
RANDOM_STATE = 42

EXCLUDED_COLS = [
    TARGET_COL,
    "encounter_id",
    "patient_id",
    "hospital_id",
    "readmission_status",
    "apache_4a_hospital_death_prob",
    "apache_4a_icu_death_prob",
]


# ---------------------------------------------------------------------
# Functions
# ---------------------------------------------------------------------

def load_feature_columns(
    dictionary_path: Path,
    feature_cols: list[str],
) -> tuple[list[str], list[str]]:
    """Load numerical and categorical feature names from the WiDS data dictionary."""
    logger.info("Loading data dictionary from %s", dictionary_path)
    df_dict = pd.read_csv(dictionary_path)

    cat_fields = df_dict[
        df_dict["Data Type"].isin(["integer", "string", "binary"])
    ]["Variable Name"].tolist()

    num_fields = df_dict[
        df_dict["Data Type"] == "numeric"
    ]["Variable Name"].tolist()

    # BMI is mislabeled in the original data dictionary
    if "bmi" in cat_fields:
        cat_fields.remove("bmi")
    if "bmi" not in num_fields:
        num_fields.append("bmi")

    feature_set = set(feature_cols)
    categorical_cols = [c for c in cat_fields if c in feature_set]
    numerical_cols = [c for c in num_fields if c in feature_set]

    logger.info(
        "Dictionary mapping | %d numerical features | %d categorical features",
        len(numerical_cols),
        len(categorical_cols),
    )
    return numerical_cols, categorical_cols


def load_split(path: Path) -> tuple[pd.DataFrame, pd.Series]:
    """Load a dataset split, drop excluded columns, and separate features from target."""
    logger.info("Loading %s", path.name)
    df = pd.read_csv(path)

    cols_to_drop = [c for c in EXCLUDED_COLS if c in df.columns]
    X = df.drop(columns=cols_to_drop)
    y = df[TARGET_COL]

    logger.info("Loaded %s | rows=%d | features=%d", path.name, len(X), X.shape[1])
    return X, y


def build_pipeline(
    numerical_cols: list[str],
    categorical_cols: list[str],
) -> Pipeline:
    """Build preprocessing + Random Forest pipeline."""
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    numerical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", categorical_pipeline, categorical_cols),
            ("num", numerical_pipeline, numerical_cols),
        ],
        remainder="drop",
    )

    rf_clf = RandomForestClassifier(
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )

    return Pipeline(
        steps=[
            ("preprocess", preprocessor),
            ("clf", rf_clf),
        ]
    )


def tune_model(
    pipeline: Pipeline,
    X_train: pd.DataFrame,
    y_train: pd.Series,
) -> RandomizedSearchCV:
    """Run randomized hyperparameter search on the training split."""
    param_distributions = {
        "clf__n_estimators": randint(5, 50),
        "clf__criterion": ["gini", "entropy"],
        "clf__max_features": ["sqrt", "log2"],
        "clf__max_depth": [10, 20, 30],
        "clf__min_samples_split": randint(2, 21),
        "clf__min_samples_leaf": randint(1, 11),
        "clf__bootstrap": [True, False],
    }

    logger.info("Starting RandomizedSearchCV on training split...")
    search = RandomizedSearchCV(
        estimator=pipeline,
        param_distributions=param_distributions,
        n_iter=3,
        scoring="roc_auc",
        cv=3,
        random_state=RANDOM_STATE,
        n_jobs=-1,
        verbose=1,
    )
    search.fit(X_train, y_train)

    logger.info("Best 3-fold CV ROC-AUC (Train): %.4f", search.best_score_)
    logger.info("Best parameters: %s", search.best_params_)
    return search


def evaluate_split(
    estimator: Pipeline,
    X: pd.DataFrame,
    y: pd.Series,
    split_name: str,
) -> dict[str, float]:
    """Log metrics and print confusion matrix and classification report for a split."""
    logger.info("Evaluating model on %s split...", split_name)

    y_pred = estimator.predict(X)
    y_proba = estimator.predict_proba(X)[:, 1]

    roc_auc = roc_auc_score(y, y_proba)
    pr_auc = average_precision_score(y, y_proba)
    cm_norm = confusion_matrix(y, y_pred, normalize="true")

    logger.info(
        "%s | ROC-AUC: %.4f | PR-AUC: %.4f",
        split_name,
        roc_auc,
        pr_auc,
    )

    print(f"\n--- {split_name} Set Performance ---")
    print(f"ROC-AUC: {roc_auc:.4f} | PR-AUC: {pr_auc:.4f}")
    print("\nNormalized Confusion Matrix (rows = actual, cols = predicted):")
    print(pd.DataFrame(cm_norm, index=["Actual 0", "Actual 1"], columns=["Pred 0", "Pred 1"]).round(4))
    print("\nClassification Report:")
    print(classification_report(y, y_pred, digits=4))

    return {"roc_auc": roc_auc, "pr_auc": pr_auc}


def save_model(model: Pipeline, path: Path) -> None:
    """Save the fitted pipeline to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)
    logger.info("Saved best model to %s", path)


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------

def main() -> None:
    logger.info("Starting Random Forest training and evaluation script...")

    X_train, y_train = load_split(TRAIN_PATH)
    X_eval, y_eval = load_split(EVAL_PATH)

    numerical_cols, categorical_cols = load_feature_columns(
        DICTIONARY_PATH,
        X_train.columns.tolist(),
    )

    base_pipeline = build_pipeline(numerical_cols, categorical_cols)
    search = tune_model(base_pipeline, X_train, y_train)
    best_model = search.best_estimator_

    train_metrics = evaluate_split(best_model, X_train, y_train, "Train")
    eval_metrics = evaluate_split(best_model, X_eval, y_eval, "Eval")

    summary_df = pd.DataFrame(
        [
            {"split": "train", **train_metrics},
            {"split": "eval", **eval_metrics},
        ]
    )
    print("\n--- Train vs. Eval Summary ---")
    print(summary_df.to_string(index=False))

    save_model(best_model, MODEL_OUT_PATH)
    logger.info("Script completed successfully.")


if __name__ == "__main__":
    main()