"""Pytest configuration and fixtures for the project."""

import pytest
from pathlib import Path


@pytest.fixture(scope="session")
def project_root():
    """Return the project root directory."""
    return Path(__file__).parent.parent


@pytest.fixture(scope="session")
def data_dir(project_root):
    """Return the data directory path."""
    return project_root / "data"


@pytest.fixture(scope="session")
def raw_data_dir(data_dir):
    """Return the raw data directory path."""
    return data_dir / "raw"


@pytest.fixture(scope="session")
def processed_data_dir(data_dir):
    """Return the processed data directory path."""
    return data_dir / "processed"


@pytest.fixture(scope="session")
def loans_data_path(raw_data_dir):
    """Return the path to the Loans CSV file."""
    return raw_data_dir / "Loans.csv"


def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
