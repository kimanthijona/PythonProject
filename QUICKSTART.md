# Quick Start Deployment Guide

## 🚀 Get Started in 5 Minutes

### 1. Local Testing (Dev Machine)

```bash
# Clone and setup
git clone https://github.com/kimanthijona/PythonProject.git
cd my-project

# Install and test
make install
make test
```

### 2. Docker Local Test

```bash
# Build Docker image
make docker-build

# Run in development
make docker-run

# Run tests in Docker
make docker-test
```

### 3. Push to GitHub (Triggers CI/CD)

```bash
# Commit your changes
git add .
git commit -m "feat: dual metric forecast"

# Push to main (or create PR to develop)
git push origin main
```

**✅ GitHub Actions will:**
- ✓ Run tests automatically
- ✓ Lint code with ruff
- ✓ Build Docker image
- ✓ Run security checks
- ✓ Push to registry

### 4. Deploy to Production

Option A: **Manual Docker Deployment**
```bash
docker pull ghcr.io/kimanthijona/pythonproject:latest
docker run -v $(pwd)/data:/app/data ghcr.io/kimanthijona/pythonproject:latest
```

Option B: **Kubernetes Deployment**
```bash
kubectl apply -f k8s-deployment.yaml
kubectl rollout status deployment/forecast-model
```

---

## 📊 Verify Deployment

```bash
# Check container running
docker ps

# View logs
docker logs -f [container-id]

# Check output files
ls -la data/processed/forecast_dual_*.csv

# View forecast summary
head -20 data/processed/forecast_dual_combined.csv
```

---

## 🛠️ Troubleshooting

| Issue | Solution |
|-------|----------|
| Tests fail locally | Run `make test` and check test output |
| Docker build fails | Run `docker build --no-cache -t forecast:latest .` |
| Data not found | Ensure `data/raw/Loans.csv` exists |
| CI/CD fails on push | Check GitHub Actions logs in Actions tab |
| Container won't start | Run `docker logs [container-id]` for errors |

---

## 📚 Full Documentation

See [DEPLOYMENT.md](DEPLOYMENT.md) for comprehensive deployment guide.

---

## 🎯 Key Commands

```bash
# Development
make run              # Run forecast locally
make test             # Run tests
make lint             # Check code style
make format           # Auto-format code

# Docker
make docker-build     # Build image
make docker-run       # Run locally in Docker
make docker-test      # Test in Docker
make docker-push      # Push to registry

# CI/CD
git push origin main  # Trigger automated pipeline
```

---

## 📋 Checklist for First Deploy

- [ ] Run `make test` locally ✅
- [ ] Run `make docker-build` ✅
- [ ] Push to main: `git push origin main` ✅
- [ ] Wait for GitHub Actions (5-10 min) ✅
- [ ] Verify in Actions tab - all green ✅
- [ ] Image in registry: `ghcr.io/kimanthijona/pythonproject:main` ✅
- [ ] Pull and test: `docker pull ghcr.io/kimanthijona/pythonproject:main` ✅
- [ ] Ready for production! 🎉

---

**Questions?** Check [DEPLOYMENT.md](DEPLOYMENT.md) or GitHub Issues.
