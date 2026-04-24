"""Demo: Dual metric ARIMA forecasting for loans count and disbursement amounts (3-year)."""

from pathlib import Path

import pandas as pd

from my_project.data import load_loans_data, validate_data
from my_project.forecast_dual import DualMetricForecaster


def main() -> None:
    """Forecast both loan count and disbursement amounts for 3 years."""
    # Load data
    data_path = Path(__file__).parent.parent.parent / "data" / "raw" / "Loans.csv"

    if not data_path.exists():
        print(f"❌ Data file not found: {data_path}")
        return

    print("=" * 90)
    print("📊 DUAL METRIC ARIMA FORECAST - LOANS COUNT & DISBURSEMENT AMOUNTS (3-YEARS)")
    print("=" * 90)

    print(f"\n📂 Loading data from {data_path}")
    df = load_loans_data(data_path)
    validate_data(df)
    print(f"✅ Loaded {len(df)} loan records")

    # Prepare data
    print("\n📊 Preparing daily time series for both metrics...")
    forecaster = DualMetricForecaster(order=(1, 1, 1))
    daily_amounts, daily_counts = forecaster.prepare_data(df)

    print(f"\n✅ Aggregated into {len(daily_amounts)} daily records")
    print(f"\n   📈 DISBURSEMENT AMOUNTS:")
    print(f"      Date range: {daily_amounts.index[0]} to {daily_amounts.index[-1]}")
    print(f"      Range: ₦{daily_amounts.min():.2f} - ₦{daily_amounts.max():.2f}")
    print(f"      Mean: ₦{daily_amounts.mean():.2f}")
    print(f"      Std Dev: ₦{daily_amounts.std():.2f}")

    print(f"\n   📊 LOAN COUNTS:")
    print(f"      Range: {int(daily_counts.min())} - {int(daily_counts.max())} loans/day")
    print(f"      Mean: {daily_counts.mean():.1f} loans/day")
    print(f"      Std Dev: {daily_counts.std():.1f}")

    # Fit models
    print("\n🔧 Fitting ARIMA(1,1,1) models for both metrics...")
    fit_result = forecaster.fit(daily_amounts, daily_counts)

    if "error" in fit_result:
        print(f"❌ Error: {fit_result['error']}")
        return

    print(f"✅ Models fitted successfully")
    print(f"\n   💰 DISBURSEMENT AMOUNT MODEL:")
    print(f"      AIC: {fit_result['amount_aic']:.2f}")
    print(f"      BIC: {fit_result['amount_bic']:.2f}")
    print(f"      RMSE: ₦{fit_result['amount_rmse']:.2f}")

    print(f"\n   📋 LOAN COUNT MODEL:")
    print(f"      AIC: {fit_result['count_aic']:.2f}")
    print(f"      BIC: {fit_result['count_bic']:.2f}")
    print(f"      RMSE: {fit_result['count_rmse']:.1f} loans")

    # Evaluate
    print("\n📈 Model evaluation (in-sample)...")
    eval_metrics = forecaster.evaluate(daily_amounts, daily_counts)

    print(f"\n   💰 DISBURSEMENT AMOUNT METRICS:")
    print(f"      MAE: ₦{eval_metrics['amount_mae']:.2f}")
    print(f"      RMSE: ₦{eval_metrics['amount_rmse']:.2f}")
    print(f"      R² Score: {eval_metrics['amount_r2']:.4f} ✅")

    print(f"\n   📋 LOAN COUNT METRICS:")
    print(f"      MAE: {eval_metrics['count_mae']:.2f} loans")
    print(f"      RMSE: {eval_metrics['count_rmse']:.2f} loans")
    print(f"      R² Score: {eval_metrics['count_r2']:.4f} ✅")

    # Forecast for 3 years
    forecast_days = 365 * 3
    print(f"\n🔮 Forecasting next {forecast_days} days (3 years)...")
    forecast = forecaster.forecast(steps=forecast_days)
    print(f"✅ Generated {len(forecast)} day forecast")

    # 3-year summary
    print("\n📊 3-YEAR FORECAST SUMMARY")
    print(f"\n   💰 DISBURSEMENT AMOUNTS:")
    print(f"      Average daily: ₦{forecast['amount_forecast'].mean():,.2f}")
    print(f"      Min forecast: ₦{forecast['amount_forecast'].min():,.2f}")
    print(f"      Max forecast: ₦{forecast['amount_forecast'].max():,.2f}")
    print(f"      Total (3 years): ₦{forecast['amount_forecast'].sum():,.2f}")

    print(f"\n   📋 LOAN COUNTS:")
    print(f"      Average daily: {forecast['count_forecast'].mean():.1f} loans")
    print(f"      Min forecast: {forecast['count_forecast'].min():.0f} loans")
    print(f"      Max forecast: {forecast['count_forecast'].max():.0f} loans")
    print(f"      Total (3 years): {forecast['count_forecast'].sum():.0f} loans")

    # Monthly summary
    print("\n📅 MONTHLY FORECAST SUMMARY (Year 1)")
    forecast['month'] = forecast.index.to_period('M')

    monthly_summary = forecast.groupby('month').agg({
        'amount_forecast': ['mean', 'sum'],
        'count_forecast': ['mean', 'sum'],
    })

    print("\nDate            Amount/Day (Avg)    Amount/Month (Sum)      Loans/Day (Avg)    Loans/Month (Sum)")
    print("-" * 100)
    for month, row in monthly_summary.head(12).iterrows():
        amount_daily = row[('amount_forecast', 'mean')]
        amount_monthly = row[('amount_forecast', 'sum')]
        count_daily = row[('count_forecast', 'mean')]
        count_monthly = row[('count_forecast', 'sum')]
        print(f"{str(month):15} ₦{amount_daily:>15,.0f}    ₦{amount_monthly:>15,.0f}    {count_daily:>15.1f}    {count_monthly:>15.0f}")

    # Combine historical and forecast data
    print("\n📊 Combining historical data with forecast...")
    
    # Create historical dataframe with actual values
    historical_df = pd.DataFrame(index=daily_amounts.index)
    historical_df['amount_actual'] = daily_amounts
    historical_df['amount_forecast'] = None  # No forecast for historical
    historical_df['amount_lower_ci'] = None
    historical_df['amount_upper_ci'] = None
    historical_df['count_actual'] = daily_counts
    historical_df['count_forecast'] = None  # No forecast for historical
    historical_df['count_lower_ci'] = None
    historical_df['count_upper_ci'] = None
    historical_df['data_type'] = 'historical'
    
    # Prepare forecast dataframe
    forecast_clean = forecast.drop('month', axis=1)
    forecast_df = pd.DataFrame(index=forecast_clean.index)
    forecast_df['amount_actual'] = None
    forecast_df['amount_forecast'] = forecast_clean['amount_forecast']
    forecast_df['amount_lower_ci'] = forecast_clean['amount_lower_ci']
    forecast_df['amount_upper_ci'] = forecast_clean['amount_upper_ci']
    forecast_df['count_actual'] = None
    forecast_df['count_forecast'] = forecast_clean['count_forecast']
    forecast_df['count_lower_ci'] = forecast_clean['count_lower_ci']
    forecast_df['count_upper_ci'] = forecast_clean['count_upper_ci']
    forecast_df['data_type'] = 'forecast'
    
    # Combine both
    combined_output = pd.concat([historical_df, forecast_df])
    combined_output.index.name = 'date'
    
    # Save combined data
    output_dir = Path(__file__).parent.parent.parent / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    combined_output.to_csv(output_dir / "forecast_dual_combined.csv")
    print(f"\n💾 Combined historical + forecast saved to {output_dir / 'forecast_dual_combined.csv'}")
    print(f"   📊 Total rows: {len(combined_output)} (Historical: {len(historical_df)}, Forecast: {len(forecast_df)})")

    monthly_summary.to_csv(output_dir / "forecast_dual_monthly.csv")
    print(f"💾 Monthly summary saved to {output_dir / 'forecast_dual_monthly.csv'}")

    # Model summaries
    print("\n" + "=" * 90)
    print("📋 DISBURSEMENT AMOUNT MODEL SUMMARY")
    print("=" * 90)
    amount_summary, count_summary = forecaster.summary()
    print(amount_summary)

    print("\n" + "=" * 90)
    print("📋 LOAN COUNT MODEL SUMMARY")
    print("=" * 90)
    print(count_summary)

    # Sample forecast
    print("\n" + "=" * 90)
    print("📈 FORECAST SAMPLE (First 30 Days)")
    print("=" * 90)
    sample_cols = ['amount_forecast', 'amount_lower_ci', 'amount_upper_ci',
                   'count_forecast', 'count_lower_ci', 'count_upper_ci']
    sample = forecast[sample_cols].head(30)
    sample_rounded = sample.round(0)
    print(sample_rounded.to_string())

    print("\n✅ Dual metric forecast complete!")


if __name__ == "__main__":
    main()
