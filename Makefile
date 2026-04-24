.PHONY: help install dev test lint format clean docker-build docker-run docker-push deploy

help:
	@echo "🚀 Forecast Model - Deployment & Development Commands"
	@echo ""
	@echo "Development:"
	@echo "  make install       - Install dependencies with uv"
	@echo "  make dev           - Install dev dependencies"
	@echo "  make test          - Run tests with pytest"
	@echo "  make lint          - Run ruff linter"
	@echo "  make format        - Format code with ruff"
	@echo "  make coverage      - Run tests with coverage report"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build  - Build Docker image"
	@echo "  make docker-run    - Run Docker container (dev mode)"
	@echo "  make docker-test   - Run tests in Docker"
	@echo "  make docker-prod   - Run Docker container (prod mode)"
	@echo "  make docker-push   - Push Docker image to registry"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean         - Clean build artifacts and cache"
	@echo "  make run           - Run forecast demo locally"
	@echo "  make deploy        - Full deployment pipeline"

# Development targets
install:
	@echo "📦 Installing dependencies with uv..."
	uv pip install -e .

dev:
	@echo "🔧 Installing dev dependencies..."
	uv pip install -e ".[dev]"

test:
	@echo "✅ Running tests..."
	pytest tests/ -v

lint:
	@echo "🔍 Linting code..."
	ruff check src/ tests/

format:
	@echo "✨ Formatting code..."
	ruff format src/ tests/

coverage:
	@echo "📊 Running tests with coverage..."
	pytest tests/ -v --cov=src/my_project --cov-report=html --cov-report=term

run:
	@echo "🚀 Running forecast demo..."
	python -m my_project.forecast_dual_demo

# Docker targets
docker-build:
	@echo "🐳 Building Docker image..."
	docker build -t forecast-model:latest .
	@echo "✅ Docker image built: forecast-model:latest"

docker-run:
	@echo "🐳 Running Docker container (dev mode)..."
	docker-compose up forecast-dev

docker-test:
	@echo "🐳 Running tests in Docker..."
	docker-compose up forecast-test

docker-prod:
	@echo "🐳 Running Docker container (prod mode)..."
	docker-compose up forecast-prod

docker-push:
	@echo "🐳 Pushing Docker image to registry..."
	docker push ghcr.io/kimanthijona/pythonproject:latest
	@echo "✅ Docker image pushed"

# Utility targets
clean:
	@echo "🧹 Cleaning build artifacts..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf build/ dist/ *.egg-info 2>/dev/null || true
	rm -rf .pytest_cache/ .coverage htmlcov/ 2>/dev/null || true
	rm -rf .tox/ .mypy_cache/ 2>/dev/null || true
	@echo "✅ Clean complete"

deploy: test docker-build
	@echo "🚀 Deployment pipeline complete!"
	@echo "Next steps:"
	@echo "  1. Review docker image: docker images forecast-model"
	@echo "  2. Push to registry: make docker-push"
	@echo "  3. Deploy to production: see DEPLOYMENT.md"

# Help and information
info:
	@echo "📋 Project Information"
	@echo "Project: Dual Metric ARIMA Forecast"
	@echo "Python: 3.12+"
	@echo "Main Entry: python -m my_project.forecast_dual_demo"
	@echo ""
	@echo "Data Location: data/raw/Loans.csv"
	@echo "Output Location: data/processed/"
	@echo ""
	@echo "Key Files:"
	@echo "  - src/my_project/forecast_dual.py - Core model"
	@echo "  - src/my_project/forecast_dual_demo.py - Demo script"
	@echo "  - tests/test_forecast_dual.py - Unit tests"
	@echo "  - Dockerfile - Container configuration"
	@echo "  - DEPLOYMENT.md - Deployment guide"
