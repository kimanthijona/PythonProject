"# Dual Metric ARIMA Forecast Model

A production-ready machine learning project that forecasts both **daily loan counts** and **disbursement amounts** using ARIMA time-series models.

## 📊 Features

- **Dual Metric Forecasting**: Simultaneous prediction of loan counts and disbursement amounts
- **ARIMA Models**: Separate ARIMA(1,1,1) models for each metric with 95% confidence intervals
- **Historical Integration**: Combined output with actual historical data + 3-year forecast
- **High Accuracy**: 
  - Disbursement Amounts: R² = 0.8517 (85.17% variance explained)
  - Loan Counts: R² = 0.7815 (78.15% variance explained)
- **Production Ready**: Docker containerization, CI/CD pipelines, comprehensive testing

## 🚀 Quick Start

### Local Development (5 minutes)

```bash
# Clone repository
git clone https://github.com/kimanthijona/PythonProject.git
cd my-project

# Install dependencies
make install

# Run forecast
make run

# Test
make test
```

### Docker Deployment

```bash
# Build image
make docker-build

# Run in development
make docker-run

# Run tests
make docker-test
```

## 📂 Project Structure

```
my-project/
├── src/my_project/
│   ├── forecast_dual.py          # Core DualMetricForecaster class
│   ├── forecast_dual_demo.py      # Demo script generating 3-year forecast
│   ├── forecast.py               # Single-metric ARIMA forecaster
│   ├── data.py                   # Data loading utilities
│   └── main.py                   # Revenue analysis module
├── tests/
│   ├── test_forecast_dual.py      # Unit tests for dual metric model
│   ├── test_forecast.py          # Unit tests for single metric
│   ├── test_data.py              # Data loading tests
│   └── conftest.py               # Pytest configuration
├── data/
│   ├── raw/Loans.csv             # Source data (40,955 records)
│   └── processed/
│       ├── forecast_dual_combined.csv        # Historical + 3-year forecast
│       ├── forecast_dual_monthly.csv         # Monthly aggregates
│       └── forecast_3years.csv               # Single metric forecast
├── Dockerfile                    # Docker image definition
├── docker-compose.yml            # Multi-environment compose config
├── pyproject.toml               # Project dependencies (uv)
├── DEPLOYMENT.md                # Comprehensive deployment guide
├── QUICKSTART.md                # 5-minute quick start guide
└── Makefile                     # Convenient make commands

```

## 📈 Model Performance

### Disbursement Amounts
```
AIC: 31,056.26
BIC: 31,071.20
RMSE: ₦443,313.86
R² Score: 0.8517
MAE: ₦200,566.98
```

### Loan Counts
```
AIC: 9,705.10
BIC: 9,720.05
RMSE: 21.9 loans
R² Score: 0.7815
MAE: 10.71 loans
```

## 📊 Forecast Summary (3 Years)

| Metric | Value |
|--------|-------|
| Average Daily Disbursement | ₦3,624,861 |
| Total 3-Year Disbursement | ₦3.97 Billion |
| Average Daily Loans | 148.7 loans |
| Total 3-Year Loans | 162,863 loans |

## 🐳 Docker

### Build
```bash
docker build -t forecast-model:latest .
```

### Run
```bash
# Development
docker-compose up forecast-dev

# Testing
docker-compose up forecast-test

# Production
docker-compose up forecast-prod
```

## 🔄 CI/CD Pipeline

GitHub Actions workflows in `.github/workflows/`:

1. **ci-cd.yml**: Main pipeline (test, build, security, deploy)
2. **pull-request.yml**: PR validation
3. **docker.yml**: Docker build and push

### Automatic Workflows
- ✅ Tests run on every push and PR
- ✅ Docker images built and pushed on main branch
- ✅ Security scanning with Bandit and Safety
- ✅ Code linting with ruff

## 📋 Prerequisites

- Python 3.12+
- uv package manager
- Docker & Docker Compose (for containerization)
- Git

## 💾 Dependencies

### Production
- numpy 2.4.4
- pandas 3.0.2
- polars 1.0.0
- scikit-learn 1.5.3
- statsmodels 0.14.1

### Development
- pytest 9.0.3
- ruff 0.15.11
- coverage

See `pyproject.toml` for full dependency specifications.

## 📖 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - 5-minute deployment guide
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Comprehensive deployment documentation
- **[pyproject.toml](pyproject.toml)** - Project configuration

## 🧪 Testing

```bash
# Run all tests
make test

# Run with coverage report
make coverage

# Run specific test file
pytest tests/test_forecast_dual.py -v

# Run with markers
pytest -m "unit" tests/
```

## 📊 Data Input

### Source Data: `data/raw/Loans.csv`
- **Records**: 40,955 loan transactions
- **Date Range**: 2021-05-20 to 2026-04-23 (5 years)
- **Columns**: DISBURSEMENT_DATE, DISBURSEMENT_AMOUNT, etc.
- **Aggregation**: Daily summation for both metrics

### Output Files
1. **forecast_dual_combined.csv**
   - 2,172 rows (1,077 historical + 1,095 forecast)
   - Contains actual and predicted values with confidence intervals
   
2. **forecast_dual_monthly.csv**
   - Monthly aggregates for both metrics
   - Useful for high-level planning

3. **forecast_3years.csv**
   - 3-year forecast with confidence intervals

## 🚢 Deployment Options

### 1. Docker Standalone
```bash
docker run -v $(pwd)/data:/app/data forecast-model:latest
```

### 2. Docker Compose
```bash
docker-compose up forecast-prod
```

### 3. Kubernetes
```bash
kubectl apply -f k8s-deployment.yaml
```

### 4. GitHub Container Registry
```bash
docker pull ghcr.io/kimanthijona/pythonproject:latest
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions.

## 🔒 Security

- Code scanning with Bandit
- Dependency vulnerability checks with Safety
- Non-root container execution
- Minimal base image (python:3.12-slim)
- Read-only production volumes

## 📝 Make Commands

```bash
make help         # Show all available commands
make install      # Install dependencies
make dev          # Install dev dependencies
make test         # Run tests
make lint         # Lint code
make format       # Format code
make coverage     # Generate coverage report
make run          # Run forecast locally
make docker-build # Build Docker image
make docker-run   # Run Docker (dev)
make docker-test  # Run tests in Docker
make docker-prod  # Run Docker (prod)
make docker-push  # Push to registry
make clean        # Clean artifacts
make deploy       # Full deployment pipeline
```

## 🎯 Workflow

1. **Develop**: `make test && make lint`
2. **Commit**: `git commit -m "feature: ..."`
3. **Push**: `git push origin main`
4. **CI/CD**: Automated testing, building, and deployment
5. **Deploy**: Manual trigger or automatic on main branch

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Import errors | Run `make install` |
| Tests fail | Check `make test` output |
| Docker issues | Run `docker build --no-cache` |
| Data not found | Verify `data/raw/Loans.csv` exists |
| Permission denied | Check file permissions |

See [DEPLOYMENT.md](DEPLOYMENT.md#troubleshooting) for more details.

## 📞 Support

- **Issues**: Open GitHub issue
- **Documentation**: See [DEPLOYMENT.md](DEPLOYMENT.md)
- **Questions**: Check [QUICKSTART.md](QUICKSTART.md)

## 📜 License

MIT License - See LICENSE file for details

## 👤 Author

**kimanthijona** - [GitHub Profile](https://github.com/kimanthijona)

---

**Last Updated**: April 24, 2026

For deployment instructions, see [QUICKSTART.md](QUICKSTART.md) or [DEPLOYMENT.md](DEPLOYMENT.md)." 
