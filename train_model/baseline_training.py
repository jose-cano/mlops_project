import logging
from pathlib import Path
from config import *
from utils import load_split, evaluate_split, save_model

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

    save_model(best_model, BASELINE_MODEL_OUT_PATH)
    logger.info("Script completed successfully.")


if __name__ == "__main__":
    main()