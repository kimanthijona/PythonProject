"""Dual metric ARIMA forecasting for loans count and disbursement amounts."""

import warnings
from typing import Optional, Tuple

import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

warnings.filterwarnings("ignore")


class DualMetricForecaster:
    """ARIMA model for forecasting both loan count and disbursed amounts."""

    def __init__(self, order: Tuple[int, int, int] = (1, 1, 1)):
        """
        Initialize dual metric forecaster.

        Args:
            order: (p, d, q) tuple for ARIMA parameters.
        """
        self.order = order
        self.amount_model = None
        self.count_model = None
        self.amount_fitted = None
        self.count_fitted = None
        self.amount_data = None
        self.count_data = None

    def prepare_data(self, df: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
        """
        Prepare data for dual metric ARIMA modeling.

        Args:
            df: DataFrame with loan data

        Returns:
            Tuple of (daily_disbursement_amounts, daily_loan_counts)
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

        # Aggregate daily disbursements (amounts)
        daily_amounts = (
            df.groupby(date_col)["DISBURSEMENT_AMOUNT"].sum().sort_index()
        )

        # Count daily loans
        daily_counts = df.groupby(date_col).size().sort_index()

        return daily_amounts, daily_counts

    def fit(self, amounts: pd.Series, counts: pd.Series) -> dict:
        """
        Fit ARIMA models for both metrics.

        Args:
            amounts: Time series of daily disbursement amounts
            counts: Time series of daily loan counts

        Returns:
            Dictionary with fit statistics for both models
        """
        try:
            amounts_clean = amounts.dropna()
            counts_clean = counts.dropna()

            # Fit amount model
            self.amount_model = ARIMA(amounts_clean, order=self.order)
            self.amount_fitted = self.amount_model.fit()
            self.amount_data = amounts_clean

            # Fit count model
            self.count_model = ARIMA(counts_clean, order=self.order)
            self.count_fitted = self.count_model.fit()
            self.count_data = counts_clean

            return {
                "amount_aic": self.amount_fitted.aic,
                "amount_bic": self.amount_fitted.bic,
                "amount_rmse": np.sqrt(self.amount_fitted.mse),
                "count_aic": self.count_fitted.aic,
                "count_bic": self.count_fitted.bic,
                "count_rmse": np.sqrt(self.count_fitted.mse),
                "message": "Both models fitted successfully",
            }
        except Exception as e:
            return {"error": str(e), "message": "Failed to fit models"}

    def forecast(self, steps: int = 30) -> pd.DataFrame:
        """
        Generate dual metric forecast for next N days.

        Args:
            steps: Number of days to forecast

        Returns:
            DataFrame with forecasts and confidence intervals for both metrics
        """
        if self.amount_fitted is None or self.count_fitted is None:
            raise ValueError("Models not fitted yet. Call fit() first.")

        # Forecast amounts
        amount_result = self.amount_fitted.get_forecast(steps=steps)
        amount_ci = amount_result.conf_int(alpha=0.05)
        amount_forecast = amount_result.predicted_mean

        # Forecast counts
        count_result = self.count_fitted.get_forecast(steps=steps)
        count_ci = count_result.conf_int(alpha=0.05)
        count_forecast = count_result.predicted_mean

        # Create combined dataframe
        last_date = pd.to_datetime(self.amount_data.index[-1])
        future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=steps)

        forecast_df = pd.DataFrame(index=future_dates)
        forecast_df["amount_forecast"] = amount_forecast.values
        forecast_df["amount_lower_ci"] = amount_ci.iloc[:, 0].values
        forecast_df["amount_upper_ci"] = amount_ci.iloc[:, 1].values
        forecast_df["count_forecast"] = count_forecast.values
        forecast_df["count_lower_ci"] = count_ci.iloc[:, 0].values
        forecast_df["count_upper_ci"] = count_ci.iloc[:, 1].values

        return forecast_df

    def evaluate(self, amounts: pd.Series, counts: pd.Series) -> dict:
        """
        Evaluate both models.

        Args:
            amounts: Test set amounts
            counts: Test set counts

        Returns:
            Dictionary with evaluation metrics for both models
        """
        if self.amount_fitted is None or self.count_fitted is None:
            raise ValueError("Models not fitted yet. Call fit() first.")

        # Amount metrics
        amount_pred = self.amount_fitted.fittedvalues
        common_idx = self.amount_data.index.intersection(amount_pred.index)
        amount_actual = self.amount_data[common_idx]
        amount_pred_aligned = amount_pred[common_idx]

        amount_mae = mean_absolute_error(amount_actual, amount_pred_aligned)
        amount_rmse = np.sqrt(mean_squared_error(amount_actual, amount_pred_aligned))
        amount_r2 = r2_score(amount_actual, amount_pred_aligned)

        # Count metrics
        count_pred = self.count_fitted.fittedvalues
        common_idx = self.count_data.index.intersection(count_pred.index)
        count_actual = self.count_data[common_idx]
        count_pred_aligned = count_pred[common_idx]

        count_mae = mean_absolute_error(count_actual, count_pred_aligned)
        count_rmse = np.sqrt(mean_squared_error(count_actual, count_pred_aligned))
        count_r2 = r2_score(count_actual, count_pred_aligned)

        return {
            "amount_mae": amount_mae,
            "amount_rmse": amount_rmse,
            "amount_r2": amount_r2,
            "count_mae": count_mae,
            "count_rmse": count_rmse,
            "count_r2": count_r2,
            "samples": len(amount_actual),
        }

    def summary(self) -> Tuple[str, str]:
        """Get model summaries for both metrics."""
        if self.amount_fitted is None or self.count_fitted is None:
            return "Models not fitted yet.", "Models not fitted yet."
        return (
            str(self.amount_fitted.summary()),
            str(self.count_fitted.summary()),
        )
