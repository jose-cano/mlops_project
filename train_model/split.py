from pathlib import Path

import logging
import pandas as pd
from sklearn.model_selection import train_test_split


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SILVER_DIR = PROJECT_ROOT / "data" / "silver"
SILVER_PATH = PROJECT_ROOT / "data" / "silver" / "icu_data.csv"

TARGET = "hospital_death"

RANDOM_STATE = 42


# ---------------------------------------------------------------------
# Functions
# ---------------------------------------------------------------------

def load_data(path: Path) -> pd.DataFrame:
    """Load the curated Silver dataset."""
    logger.info("Loading data from %s", path)
    return pd.read_csv(path)


def split_data(df: pd.DataFrame):
    """
    Split data into train, eval, and test sets.

    70% Train
    15% Eval
    15% Test
    """

    train_df, temp_df = train_test_split(
        df,
        test_size=0.30,
        stratify=df[TARGET],
        random_state=RANDOM_STATE,
    )

    eval_df, test_df = train_test_split(
        temp_df,
        test_size=0.50,
        stratify=temp_df[TARGET],
        random_state=RANDOM_STATE,
    )

    logger.info(
        "Split sizes | Train: %d | Eval: %d | Test: %d",
        len(train_df),
        len(eval_df),
        len(test_df),
    )

    return train_df, eval_df, test_df


def save_split(df: pd.DataFrame, path: Path):
    """Save a dataset split."""
    logger.info("Saving %s", path.name)

    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------

def main():
    logger.info("Starting dataset split...")

    SILVER_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data(SILVER_PATH)

    train_df, eval_df, test_df = split_data(df)

    save_split(train_df, SILVER_DIR / "train.csv")
    save_split(eval_df, SILVER_DIR / "eval.csv")
    save_split(test_df, SILVER_DIR / "test.csv")

    logger.info("Dataset splitting complete.")


if __name__ == "__main__":
    main()