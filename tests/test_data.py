"""Tests for data loading and preprocessing module."""

import pandas as pd
import pytest

from my_project.data import load_loans_data, validate_data


def test_validate_data_success():
    """Test validation with required columns."""
    df = pd.DataFrame({
        "DISBURSEMENT_DATE": ["2024-01-01"],
        "DISBURSEMENT_AMOUNT": [1000],
    })

    assert validate_data(df) is True


def test_validate_data_missing_columns():
    """Test validation fails with missing columns."""
    df = pd.DataFrame({
        "OTHER_COLUMN": [1],
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_data(df)


def test_validate_data_missing_date_column():
    """Test validation fails without DISBURSEMENT_DATE."""
    df = pd.DataFrame({
        "DISBURSEMENT_AMOUNT": [1000],
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_data(df)


def test_validate_data_missing_amount_column():
    """Test validation fails without DISBURSEMENT_AMOUNT."""
    df = pd.DataFrame({
        "DISBURSEMENT_DATE": ["2024-01-01"],
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_data(df)
