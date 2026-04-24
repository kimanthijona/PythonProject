"""Demo script for ARIMA forecasting on daily disbursements (3-year forecast)."""

from pathlib import Path

import pandas as pd

from my_project.data import load_loans_data, validate_data
from my_project.forecast import ARIMAForecaster


def main() -> None:
    """Load data, train ARIMA model, and forecast daily disbursements for 3 years."""
    # Load data
    data_path = Path(__file__).parent.parent.parent / "data" / "raw" / "Loans.csv"

    if not data_path.exists():
        print(f"❌ Data file not found: {data_path}")
        print("Please ensure Loans.csv is in data/raw/ directory")
        return

    print("=" * 80)
    print("📊 ARIMA FORECAST MODEL - DAILY DISBURSEMENTS (3-YEAR FORECAST)")
    print("=" * 80)

    print(f"\n📂 Loading data from {data_path}")
    df = load_loans_data(data_path)
    validate_data(df)
    print(f"✅ Loaded {len(df)} loan records")

    # Prepare data
    print("\n📊 Preparing daily disbursement time series...")
    forecaster = ARIMAForecaster(order=(1, 1, 1))
    daily_disbursements = forecaster.prepare_data(df)
    print(f"✅ Aggregated into {len(daily_disbursements)} daily records")
    
    first_date = daily_disbursements.index[0]
    last_date = daily_disbursements.index[-1]
    if hasattr(first_date, 'strftime'):
        print(f"   Date range: {first_date.strftime('%Y-%m-%d')} to {last_date.strftime('%Y-%m-%d')}")
    else:
        print(f"   Date range: {first_date} to {last_date}")
    
    print(f"   Daily amount range: {daily_disbursements.min():.2f} - {daily_disbursements.max():.2f}")
    print(f"   Mean daily: {daily_disbursements.mean():.2f}")
    print(f"   Std dev: {daily_disbursements.std():.2f}")

    # Fit model
    print("\n🔧 Fitting ARIMA(1,1,1) model...")
    fit_result = forecaster.fit(daily_disbursements)

    if "error" in fit_result:
        print(f"❌ Error fitting model: {fit_result['error']}")
        return

    print(f"✅ Model fitted successfully")
    print(f"   AIC: {fit_result['aic']:.2f}")
    print(f"   BIC: {fit_result['bic']:.2f}")
    print(f"   RMSE: {fit_result['rmse']:.2f}")

    # Evaluate
    print("\n📈 Model evaluation (in-sample)...")
    eval_metrics = forecaster.evaluate(daily_disbursements)
    print(f"   MAE (Mean Absolute Error): {eval_metrics['mae']:.2f}")
    print(f"   RMSE (Root Mean Squared Error): {eval_metrics['rmse']:.2f}")
    print(f"   R² Score: {eval_metrics['r2_score']:.4f}")
    print(f"   Training samples: {eval_metrics['samples']}")

    # Forecast for 3 years (1095 days)
    forecast_days = 365 * 3
    print(f"\n🔮 Forecasting next {forecast_days} days (3 years)...")
    forecast = forecaster.forecast(steps=forecast_days)
    print(f"✅ Generated {len(forecast)} day forecast")

    # Summary statistics
    print("\n📋 3-Year Forecast Summary")
    print(f"   Average daily forecast: {forecast['forecast'].mean():.2f}")
    print(f"   Min forecast value: {forecast['forecast'].min():.2f}")
    print(f"   Max forecast value: {forecast['forecast'].max():.2f}")
    print(f"   95% CI Width (avg): {(forecast['upper_ci'] - forecast['lower_ci']).mean():.2f}")

    # Show first year summary by month
    print("\n📅 Monthly Forecast Summary (Year 1)")
    forecast['month'] = forecast.index.to_period('M')
    monthly_summary = forecast.groupby('month').agg({
        'forecast': ['mean', 'min', 'max', 'sum'],
        'lower_ci': 'mean',
        'upper_ci': 'mean'
    })
    monthly_summary.columns = ['Mean', 'Min', 'Max', 'Total', 'Lower_CI', 'Upper_CI']

    # Show first 12 months only
    print(monthly_summary.head(12).to_string())

    # Save forecast to CSV
    output_path = Path(__file__).parent.parent.parent / "data" / "processed" / "forecast_3years.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    forecast_output = forecast.copy()
    forecast_output.index.name = 'date'
    forecast_output.to_csv(output_path)
    print(f"\n💾 Forecast saved to {output_path}")

    # Save monthly summary
    monthly_output_path = Path(__file__).parent.parent.parent / "data" / "processed" / "forecast_monthly.csv"
    monthly_summary.to_csv(monthly_output_path)
    print(f"💾 Monthly summary saved to {monthly_output_path}")

    # Model summary
    print("\n" + "=" * 80)
    print("📋 DETAILED MODEL SUMMARY")
    print("=" * 80)
    print(forecaster.summary())

    # Sample forecast output
    print("\n" + "=" * 80)
    print("📈 FORECAST OUTPUT SAMPLE (First 30 Days)")
    print("=" * 80)
    print(forecast.head(30).to_string())

    print("\n" + "=" * 80)
    print("📈 FORECAST OUTPUT SAMPLE (Last 30 Days - 3 Years)")
    print("=" * 80)
    print(forecast.tail(30).to_string())

    print("\n✅ Forecast complete! Files saved to data/processed/")


if __name__ == "__main__":
    main()
