# TODO:

# Between load_features and build_pipeline, maybe generate domain specific features
# this must still return a list of features, e.g. categorical_cols, numerical_cols
# if it also returns a domain specific set e.g. "lab_feautures" and "vital_features",
# must modify the build_pipeline function to accept and process these features
# _________________________________________________
# Need to change build_pipeline to use better model
# maybe also specific preprocessing steps
# _________________________________________________
# tune_model needs param distribution new model, e.g xgboost
# might also need to use Optuna instead of RandomCV
# _________________________________________________
# Add MLFlow model exp tracking


import os
import logging
from pathlib import Path
from config import *
from utils import load_split, load_feature_columns, evaluate_split, save_model

import joblib
import pandas as pd
from scipy.stats import loguniform, randint, uniform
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
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.utils.validation import check_is_fitted
from xgboost import XGBClassifier

logging.basicConfig(
    filename=LOG_FILE,
    filemode="a",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    force=True
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------
# Custom preprocessing
# ---------------------------------------------------------------------

class NonMissingCount(BaseEstimator, TransformerMixin):
    def __init__(self, name: str = "non_missing_count"):
        self.name = name

    def fit(self, X, y=None):
        if hasattr(X, "shape"):
            self.n_features_in_ = X.shape[1]
        self.fitted_ = True
        return self

    def transform(self, X):
        check_is_fitted(self, "fitted_")
        df = X if isinstance(X, pd.DataFrame) else pd.DataFrame(X)
        counts = df.notna().sum(axis=1).to_numpy()
        return counts.reshape(-1, 1)

    def get_feature_names_out(self, input_features=None):
        return np.asarray([self.name], dtype=object)

# ---------------------------------------------------------------------
# Functions
# ---------------------------------------------------------------------

def build_pipeline(
    numerical_cols: list[str],
    categorical_cols: list[str],
) -> Pipeline:
    """Build preprocessing + model pipeline."""

    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )

    numerical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ('labs', NonMissingCount(), LAB_COLS),
            ('vitals', NonMissingCount(), VITAL_COLS),
            ("cat", categorical_pipeline, categorical_cols),
            ("num", numerical_pipeline, numerical_cols),
        ],
        remainder="drop",
    )

    return Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("clf", XGBClassifier())])


def tune_model(
    pipeline: Pipeline,
    X_train: pd.DataFrame,
    y_train: pd.Series,
) -> RandomizedSearchCV:
    """Run randomized hyperparameter search on the training split."""

    param_distributions = {
        "clf__n_estimators": randint(100, 701),
        "clf__max_depth": randint(2, 13),
        "clf__learning_rate": loguniform(0.01, 0.2),
        "clf__min_child_weight": randint(1, 21),
        "clf__subsample": uniform(0.6, 0.4),          # [0.6, 1.0)
        "clf__colsample_bytree": uniform(0.6, 0.4),   # [0.6, 1.0)
        "clf__reg_alpha": loguniform(1e-6, 10.0),     # optional L1 regularization
        "clf__reg_lambda": loguniform(1e-3, 10.0),    # optional L2 regularization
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
    logger.info("Starting XGBoost training and evaluation script...")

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