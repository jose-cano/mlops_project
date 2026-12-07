from pathlib import Path
import logging

import pandas as pd


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


PROJECT_ROOT = Path(__file__).resolve().parent.parent

BRONZE_PATH = PROJECT_ROOT / "data" / "bronze" / "raw.csv"
SILVER_PATH = PROJECT_ROOT / "data" / "silver" / "icu_data.csv"


def load_data(path: Path) -> pd.DataFrame:
    """Load raw data from the Bronze layer."""
    logger.info(f"Loading data from {path}")
    return pd.read_csv(path)


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate rows."""
    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    removed = before - len(df)

    logger.info(f"Removed {removed:,} duplicate rows.")

    return df


def correct_min_max_pairs(df: pd.DataFrame) -> pd.DataFrame:
    """Swap values where *_min is greater than *_max."""

    swaps = 0

    for min_col in [c for c in df.columns if c.endswith("_min")]:
        max_col = min_col.replace("_min", "_max")

        if max_col not in df.columns:
            continue

        mask = df[min_col] > df[max_col]
        swaps += mask.sum()

        df.loc[mask, [min_col, max_col]] = (
            df.loc[mask, [max_col, min_col]].to_numpy()
        )

    logger.info(f"Corrected {swaps:,} min/max inconsistencies.")

    return df


def standardize_strings(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize string columns."""

    if "apache_2_bodysystem" in df.columns:
        df["apache_2_bodysystem"] = (
            df["apache_2_bodysystem"]
            .str.strip()
            .str.title()
        )

        logger.info("Standardized values in 'apache_2_bodysystem'.")

    return df


def save_data(df: pd.DataFrame, path: Path) -> None:
    """Save curated data to the Silver layer."""

    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)

    logger.info(f"Saved curated dataset to {path}")


def main():

    logger.info("Starting ICU data ingestion pipeline...")

    df = load_data(BRONZE_PATH)

    logger.info(f"Loaded {len(df):,} rows and {df.shape[1]} columns.")

    df = remove_duplicates(df)
    df = correct_min_max_pairs(df)
    df = standardize_strings(df)

    save_data(df, SILVER_PATH)

    logger.info("Data ingestion pipeline completed successfully.")


if __name__ == "__main__":
    main()