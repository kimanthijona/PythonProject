"""Data loading and preprocessing utilities."""

from pathlib import Path

import pandas as pd


def load_loans_data(filepath: str | Path) -> pd.DataFrame:
    """
    Load loans data from CSV file.

    Args:
        filepath: Path to loans CSV file

    Returns:
        DataFrame with loan data
    """
    df = pd.read_csv(filepath)
    # Standardize column names
    df.columns = df.columns.str.strip()
    return df


def validate_data(df: pd.DataFrame) -> bool:
    """
    Validate that required columns exist.

    Args:
        df: DataFrame to validate

    Returns:
        True if valid, raises ValueError if not
    """
    # Check for either spelling of DISBURSMENT/DISBURSEMENT
    has_amount = "DISBURSEMENT_AMOUNT" in df.columns
    has_date = (
        "DISBURSEMENT_DATE" in df.columns
        or "DISBURSMENT_DATE" in df.columns
    )

    if not has_amount or not has_date:
        print(f"Available columns: {df.columns.tolist()}")
        raise ValueError(
            "Missing required columns: DISBURSEMENT_AMOUNT and DISBURSEMENT_DATE/DISBURSMENT_DATE"
        )

    return True
