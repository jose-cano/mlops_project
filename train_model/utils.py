
import logging
import joblib
import pandas as pd
from sklearn.pipeline import Pipeline
from pathlib import Path
from config import EXCLUDED_COLS, TARGET_COL

from sklearn.metrics import (
    average_precision_score,
    classification_report,
    confusion_matrix,
    roc_auc_score,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

def load_split(path: Path) -> tuple[pd.DataFrame, pd.Series]:
    """Load a dataset split, drop excluded columns, and separate features from target."""
    logger.info("Loading %s", path.name)
    df = pd.read_csv(path)

    cols_to_drop = [c for c in EXCLUDED_COLS if c in df.columns]
    X = df.drop(columns=cols_to_drop)
    y = df[TARGET_COL]

    logger.info("Loaded %s | rows=%d | features=%d", path.name, len(X), X.shape[1])
    return X, y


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


def save_model(model: Pipeline, path: Path) -> None:
    """Save the fitted pipeline to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)
    logger.info("Saved best model to %s", path)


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