from pathlib import Path
import logging
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, classification_report, roc_auc_score, f1_score, precision_score, recall_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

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
MODEL_OUT_PATH = MODELS_DIR / "baseline_logreg.joblib"

TARGET = "hospital_death"
RANDOM_STATE = 42

EXCLUDED_COLUMNS = [
    TARGET,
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

def load_feature_types(dictionary_path: Path, feature_columns: list[str]) -> tuple[list[str], list[str]]:
    """
    Load categorical and numerical feature lists from the WiDS data dictionary,
    apply known label fixes, and filter to features present in the split.
    """
    logger.info("Loading data dictionary from %s", dictionary_path)
    dictionary = pd.read_csv(dictionary_path)

    categorical = (
        dictionary[
            dictionary["Data Type"].isin(["integer", "string", "binary"])
        ]["Variable Name"]
        .tolist()
    )

    numerical = (
        dictionary[
            dictionary["Data Type"] == "numeric"
        ]["Variable Name"]
        .tolist()
    )

    # BMI is incorrectly labeled in the original dictionary.
    if "bmi" in categorical:
        categorical.remove("bmi")
    if "bmi" not in numerical:
        numerical.append("bmi")

    # Handles case if data comes with extra columns
    feature_set = set(feature_columns)
    categorical_cols = [col for col in categorical if col in feature_set and col not in EXCLUDED_COLUMNS]
    numerical_cols = [col for col in numerical if col in feature_set and col not in EXCLUDED_COLUMNS]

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

    y = df[TARGET]
    cols_to_drop = [col for col in EXCLUDED_COLUMNS if col in df.columns]
    X = df.drop(columns=cols_to_drop)

    return X, y


def build_baseline_pipeline(numerical_cols: list[str], categorical_cols: list[str]) -> Pipeline:
    """Build a preprocessing + Logistic Regression pipeline from dictionary-defined column types."""
    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numerical_cols),
            ("cat", categorical_transformer, categorical_cols),
        ],
        remainder="drop",
    )

    classifier = LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=RANDOM_STATE,
    )

    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", classifier),
        ]
    )


def evaluate_model(model: Pipeline, X_eval: pd.DataFrame, y_eval: pd.Series) -> None:
    """Evaluate the trained model on the validation (eval) set."""
    logger.info("Evaluating baseline model on eval set...")

    y_pred = model.predict(X_eval)
    y_prob = model.predict_proba(X_eval)[:, 1]

    roc_auc = roc_auc_score(y_eval, y_prob)
    pr_auc = average_precision_score(y_eval, y_prob)

    score_f1 = f1_score(y_eval, y_pred, pos_label=1)
    score_precision = precision_score(y_eval, y_pred, pos_label=1)
    score_recall = recall_score(y_eval, y_pred, pos_label=1)

    logger.info("Eval ROC-AUC: %.4f | Eval PR-AUC: %.4f", roc_auc, pr_auc)
    logger.info("Eval F1: %.4f | Eval Precision: %.4f | Eval Recall: %.4f", score_f1, score_precision, score_recall)
    print("\nClassification Report (Eval Set):")
    print(classification_report(y_eval, y_pred))


def save_model(model: Pipeline, path: Path) -> None:
    """Persist the trained pipeline to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)
    logger.info("Saved baseline model to %s", path)


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------

def main() -> None:
    logger.info("Starting baseline model training...")

    X_train, y_train = load_split(TRAIN_PATH)
    X_eval, y_eval = load_split(EVAL_PATH)

    numerical_cols, categorical_cols = load_feature_types(
        DICTIONARY_PATH,
        X_train.columns.tolist(),
    )

    pipeline = build_baseline_pipeline(numerical_cols, categorical_cols)

    logger.info("Fitting Logistic Regression baseline...")
    pipeline.fit(X_train, y_train)

    evaluate_model(pipeline, X_eval, y_eval)
    save_model(pipeline, MODEL_OUT_PATH)

    logger.info("Baseline training complete.")


if __name__ == "__main__":
    main()