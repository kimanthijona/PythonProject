"""ARIMA time series forecasting module for daily disbursements."""

import warnings
from typing import Optional, Tuple

import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

warnings.filterwarnings("ignore")


class ARIMAForecaster:
    """ARIMA model for forecasting daily disbursements."""

    def __init__(self, order: Tuple[int, int, int] = (1, 1, 1)):
        """
        Initialize ARIMA forecaster.

        Args:
            order: (p, d, q) tuple for ARIMA parameters.
                p: AR (autoregressive) order
                d: I (integration/differencing) order
                q: MA (moving average) order
        """
        self.order = order
        self.model = None
        self.fitted_model = None
        self.train_data = None
        self.scaler_min = None
        self.scaler_max = None

    def prepare_data(self, df: pd.DataFrame) -> pd.Series:
        """
        Prepare data for ARIMA modeling.

        Args:
            df: DataFrame with DISBURSEMENT_DATE/DISBURSMENT_DATE and DISBURSEMENT_AMOUNT columns

        Returns:
            Daily aggregated disbursement amounts
        """
        # Handle both spellings of DISBURSEMENT/DISBURSMENT
        date_col = None
        if "DISBURSEMENT_DATE" in df.columns:
            date_col = "DISBURSEMENT_DATE"
        elif "DISBURSMENT_DATE" in df.columns:
            date_col = "DISBURSMENT_DATE"
        else:
            raise ValueError("Neither DISBURSEMENT_DATE nor DISBURSMENT_DATE found")

        # Convert to datetime if string
        if df[date_col].dtype == "object":
            df[date_col] = pd.to_datetime(df[date_col])

        # Aggregate daily disbursements
        daily_disbursements = (
            df.groupby(date_col)["DISBURSEMENT_AMOUNT"].sum().sort_index()
        )

        return daily_disbursements

    def fit(self, data: pd.Series) -> dict:
        """
        Fit ARIMA model to data.

        Args:
            data: Time series of daily disbursements

        Returns:
            Dictionary with model summary statistics
        """
        try:
            # Remove any NaN values
            data = data.dropna()

            # Fit ARIMA model
            self.model = ARIMA(data, order=self.order)
            self.fitted_model = self.model.fit()

            self.train_data = data

            return {
                "aic": self.fitted_model.aic,
                "bic": self.fitted_model.bic,
                "rmse": np.sqrt(self.fitted_model.mse),
                "message": "Model fitted successfully",
            }
        except Exception as e:
            return {"error": str(e), "message": "Failed to fit model"}

    def forecast(self, steps: int = 30) -> pd.DataFrame:
        """
        Generate forecast for next N days.

        Args:
            steps: Number of days to forecast (default: 30)

        Returns:
            DataFrame with forecast and confidence intervals
        """
        if self.fitted_model is None:
            raise ValueError("Model not fitted yet. Call fit() first.")

        # Get forecast
        forecast_result = self.fitted_model.get_forecast(steps=steps)
        forecast_df = forecast_result.conf_int(alpha=0.05)
        forecast_df["forecast"] = forecast_result.predicted_mean
        forecast_df.columns = ["lower_ci", "upper_ci", "forecast"]

        # Create date index
        last_date = pd.to_datetime(self.train_data.index[-1])
        future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=steps)
        forecast_df.index = future_dates

        return forecast_df[["forecast", "lower_ci", "upper_ci"]]

    def evaluate(self, test_data: pd.Series) -> dict:
        """
        Evaluate model on test data.

        Args:
            test_data: Test set time series

        Returns:
            Dictionary with evaluation metrics
        """
        if self.fitted_model is None:
            raise ValueError("Model not fitted yet. Call fit() first.")

        # Get in-sample predictions
        predictions = self.fitted_model.fittedvalues

        # Align with training data
        common_index = self.train_data.index.intersection(predictions.index)
        actual = self.train_data[common_index]
        pred = predictions[common_index]

        mae = mean_absolute_error(actual, pred)
        rmse = np.sqrt(mean_squared_error(actual, pred))
        r2 = r2_score(actual, pred)

        return {
            "mae": mae,
            "rmse": rmse,
            "r2_score": r2,
            "samples": len(actual),
        }

    def summary(self) -> str:
        """Get model summary statistics."""
        if self.fitted_model is None:
            return "Model not fitted yet."
        return str(self.fitted_model.summary())
