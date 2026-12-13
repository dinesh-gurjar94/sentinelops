# SentinelOps

Autonomous Incident Recovery & DevSecOps Platform — Day 1 starter.

## Implemented
Flask API, health endpoint, Prometheus instrumentation, controlled order failures, unit tests, non-root multi-stage Docker build and local two-instance simulation. No AWS resources required.

## Run locally (Ubuntu WSL2)
```bash
cd application
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -v
cd ..
docker compose up --build -d
curl http://localhost:5000/health
curl http://localhost:5001/api/orders
curl http://localhost:5001/metrics
docker compose down
```
Stable instance: port 5000. Faulty instance: port 5001 (80% simulated order errors; health remains OK intentionally). Both use the same image with different configuration. These are not real orders.

## Planned architecture
GitHub -> Jenkins tests and Trivy -> ECR -> Argo CD / Argo Rollouts -> K3s -> Prometheus / Alertmanager -> Python incident engine. Terraform provisions AWS resources. Grafana visualizes metrics.

## Roadmap
- Day 2: Jenkins, security scanning and ECR.
- Day 3: Kubernetes, Helm and GitOps.
- Day 4: Monitoring and incident engine.
- Day 5: Canary abort, AWS demonstration and measured recovery.

These stages are not implemented yet. This is a learning prototype, not a production-ready service. Dependency pins are initial selections, not a security certification; scan and update before deployment. Base image digest and transitive dependency locking remain future work.

## Publish
Open this folder in VS Code, review files, initialize Git, commit and publish to GitHub. Never commit credentials or Terraform state.
