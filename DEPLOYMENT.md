# Deployment Guide

This guide covers building, testing, and deploying the Dual Metric ARIMA Forecast project.

## Table of Contents
1. [Local Development](#local-development)
2. [Docker Build & Run](#docker-build--run)
3. [CI/CD Pipeline](#cicd-pipeline)
4. [Production Deployment](#production-deployment)
5. [Environment Configuration](#environment-configuration)
6. [Monitoring & Health Checks](#monitoring--health-checks)

---

## Local Development

### Prerequisites
- Python 3.12+
- uv package manager
- Git

### Setup
```bash
# Clone repository
git clone https://github.com/kimanthijona/PythonProject.git
cd my-project

# Create virtual environment with uv
uv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
uv pip install -e .

# Install dev dependencies
uv pip install -e ".[dev]"
```

### Run Local Development
```bash
# Run the forecast demo
python -m my_project.forecast_dual_demo

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=src/my_project

# Lint code
ruff check src/ tests/

# Format code
ruff format src/ tests/
```

---

## Docker Build & Run

### Build Docker Image
```bash
# Build Docker image
docker build -t forecast-model:latest .

# Build with specific tag
docker build -t ghcr.io/kimanthijona/pythonproject:v1.0.0 .
```

### Run Docker Container

#### Development Mode
```bash
docker-compose up forecast-dev
```

#### Test Mode
```bash
docker-compose up forecast-test
```

#### Production Mode
```bash
docker-compose up forecast-prod
```

#### Single Container Run
```bash
# Interactive run with shell
docker run -it forecast-model:latest /bin/bash

# Run forecast demo
docker run -v $(pwd)/data:/app/data forecast-model:latest \
  python -m my_project.forecast_dual_demo

# Run tests
docker run forecast-model:latest pytest tests/ -v
```

### Docker Compose Commands
```bash
# Start specific service
docker-compose up [service-name]

# Run in detached mode
docker-compose up -d

# View logs
docker-compose logs -f [service-name]

# Stop services
docker-compose down

# Clean up all containers and images
docker-compose down --rmi all
```

---

## CI/CD Pipeline

### GitHub Actions Workflow

The project includes automated CI/CD via `.github/workflows/ci-cd.yml` with:

1. **Testing Stage**
   - Code linting with ruff
   - Format checking
   - Unit tests with pytest
   - Coverage reporting to Codecov

2. **Building Stage**
   - Docker image build and push
   - Multi-platform builds with Buildx
   - GitHub Container Registry (ghcr.io)

3. **Security Stage**
   - Bandit security scanning
   - Dependency vulnerability checks with Safety

4. **Deployment Stage**
   - Manual trigger for production
   - Runs only on main branch

### Trigger CI/CD Pipeline

```bash
# Push to main or develop
git push origin main

# Create pull request to trigger tests
# Merge to main triggers full pipeline
```

### Check Pipeline Status
- Go to GitHub repository
- Click "Actions" tab
- View workflow runs and logs

---

## Production Deployment

### Docker Registry Setup

#### GitHub Container Registry (GHCR)

```bash
# Authenticate with GitHub token
export CR_PAT=your_github_token
echo $CR_PAT | docker login ghcr.io -u USERNAME --password-stdin

# Build and tag image
docker build -t ghcr.io/kimanthijona/pythonproject:v1.0.0 .

# Push to registry
docker push ghcr.io/kimanthijona/pythonproject:v1.0.0

# Pull from registry
docker pull ghcr.io/kimanthijona/pythonproject:v1.0.0
```

#### Docker Hub

```bash
# Authenticate with Docker Hub
docker login

# Build and tag
docker build -t yourusername/forecast-model:v1.0.0 .

# Push to hub
docker push yourusername/forecast-model:v1.0.0
```

### Kubernetes Deployment (Optional)

Create `k8s-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: forecast-model
  labels:
    app: forecast
spec:
  replicas: 1
  selector:
    matchLabels:
      app: forecast
  template:
    metadata:
      labels:
        app: forecast
    spec:
      containers:
      - name: forecast
        image: ghcr.io/kimanthijona/pythonproject:v1.0.0
        imagePullPolicy: IfNotPresent
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        volumeMounts:
        - name: data
          mountPath: /app/data
      volumes:
      - name: data
        persistentVolumeClaim:
          claimName: forecast-data-pvc
```

Deploy:
```bash
kubectl apply -f k8s-deployment.yaml
```

---

## Environment Configuration

### Environment Variables

Create `.env` file in project root:

```env
# Environment
ENVIRONMENT=production

# Data paths
DATA_RAW_PATH=data/raw
DATA_PROCESSED_PATH=data/processed

# Model parameters
ARIMA_ORDER=1,1,1
FORECAST_DAYS=1095

# Logging
LOG_LEVEL=INFO
```

### Load Environment Variables

Update code to use:
```python
import os
from dotenv import load_dotenv

load_dotenv()

ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')
FORECAST_DAYS = int(os.getenv('FORECAST_DAYS', 1095))
```

### Docker Environment File

Use `.env.production`:
```bash
docker run --env-file .env.production forecast-model:latest
```

---

## Monitoring & Health Checks

### Health Check Endpoint

The Dockerfile includes a health check:
```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import sys; print('healthy')" || exit 1
```

### View Container Health
```bash
docker ps --filter "name=forecast"
# CONTAINER ID  STATUS                   PORTS
# abc123def456  Up 2 minutes (healthy)   
```

### Logging

```bash
# View logs from container
docker logs forecast-prod

# Follow logs in real-time
docker logs -f forecast-prod

# Get last 100 lines
docker logs --tail 100 forecast-prod
```

### Metrics & Monitoring

For production monitoring, integrate with:
- **Prometheus** - Metrics collection
- **Grafana** - Visualization
- **ELK Stack** - Log aggregation

---

## Troubleshooting

### Docker Build Issues

```bash
# Clear Docker build cache
docker builder prune

# Rebuild without cache
docker build --no-cache -t forecast-model:latest .

# Check Docker daemon
docker info

# Diagnose Docker issues
docker run --rm -it ubuntu bash
```

### Container Runtime Issues

```bash
# Inspect container
docker inspect forecast-prod

# View resource usage
docker stats forecast-prod

# Debug shell access
docker exec -it forecast-prod /bin/bash

# Check logs for errors
docker logs forecast-prod | grep -i error
```

### Test Execution Issues

```bash
# Run tests with verbose output
docker-compose up forecast-test -v

# Test individual modules
docker run forecast-model:latest pytest tests/test_forecast_dual.py -v

# Run with specific markers
docker run forecast-model:latest pytest -m "unit" tests/
```

---

## Deployment Checklist

- [ ] Update version in `pyproject.toml`
- [ ] Run local tests: `pytest tests/ -v`
- [ ] Run ruff checks: `ruff check src/`
- [ ] Build Docker image: `docker build -t forecast:v1.0.0 .`
- [ ] Test Docker image: `docker run forecast:v1.0.0`
- [ ] Tag Docker image for registry
- [ ] Push to container registry
- [ ] Update Kubernetes manifests (if applicable)
- [ ] Deploy to staging environment
- [ ] Run integration tests
- [ ] Deploy to production
- [ ] Monitor application health
- [ ] Verify forecast outputs

---

## Support & Documentation

- **Code Documentation**: See docstrings in `src/my_project/`
- **Tests**: See examples in `tests/`
- **Data Format**: See `data/raw/Loans.csv` structure
- **API Reference**: See `README.md`

---

## License

Project under MIT License

## Contact

Maintained by: kimanthijona
