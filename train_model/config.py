from pathlib import Path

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
BASELINE_MODEL_OUT_PATH = MODELS_DIR / "baseline_model.joblib"
MODEL_OUT_PATH = MODELS_DIR / "model_1.joblib"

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

