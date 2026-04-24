"""Tests for ARIMA forecasting module."""

import numpy as np
import pandas as pd
import pytest

from my_project.forecast import ARIMAForecaster


@pytest.fixture
def sample_time_series():
    """Create sample time series data for testing."""
    dates = pd.date_range(start="2024-01-01", periods=100)
    # Simple time series with trend
    values = np.linspace(1000, 2000, 100) + np.random.normal(0, 100, 100)
    return pd.Series(values, index=dates)


def test_forecaster_initialization():
    """Test ARIMA forecaster initialization."""
    forecaster = ARIMAForecaster(order=(1, 1, 1))
    assert forecaster.order == (1, 1, 1)
    assert forecaster.fitted_model is None


def test_forecaster_fit(sample_time_series):
    """Test model fitting."""
    forecaster = ARIMAForecaster(order=(1, 1, 1))
    result = forecaster.fit(sample_time_series)

    assert "error" not in result
    assert "aic" in result
    assert "bic" in result
    assert "rmse" in result
    assert forecaster.fitted_model is not None


def test_forecaster_forecast(sample_time_series):
    """Test forecasting."""
    forecaster = ARIMAForecaster(order=(1, 1, 1))
    forecaster.fit(sample_time_series)

    forecast = forecaster.forecast(steps=30)

    assert len(forecast) == 30
    assert "forecast" in forecast.columns
    assert "lower_ci" in forecast.columns
    assert "upper_ci" in forecast.columns
    # Confidence intervals should be wider than point forecast
    assert (forecast["upper_ci"] > forecast["forecast"]).all()
    assert (forecast["lower_ci"] < forecast["forecast"]).all()


def test_forecaster_evaluate(sample_time_series):
    """Test model evaluation."""
    forecaster = ARIMAForecaster(order=(1, 1, 1))
    forecaster.fit(sample_time_series)

    metrics = forecaster.evaluate(sample_time_series)

    assert "mae" in metrics
    assert "rmse" in metrics
    assert "r2_score" in metrics
    assert "samples" in metrics
    assert metrics["mae"] >= 0
    assert metrics["rmse"] >= 0


def test_forecast_before_fit():
    """Test that forecasting without fitting raises error."""
    forecaster = ARIMAForecaster(order=(1, 1, 1))

    with pytest.raises(ValueError, match="Model not fitted"):
        forecaster.forecast()


def test_evaluate_before_fit():
    """Test that evaluation without fitting raises error."""
    forecaster = ARIMAForecaster(order=(1, 1, 1))
    sample_data = pd.Series([1, 2, 3, 4, 5])

    with pytest.raises(ValueError, match="Model not fitted"):
        forecaster.evaluate(sample_data)
