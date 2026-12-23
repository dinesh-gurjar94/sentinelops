# SentinelOps

### Open-Source DevSecOps & Automated Recovery Platform

![License](https://img.shields.io/badge/License-MIT-green)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![AWS](https://img.shields.io/badge/Cloud-AWS-orange)
![Kubernetes](https://img.shields.io/badge/Kubernetes-K3s-blue)
![Status](https://img.shields.io/badge/Status-Active_Development-yellow)

## Overview

SentinelOps is an open-source DevSecOps project designed
to demonstrate secure application delivery, infrastructure
monitoring and automated incident recovery.

The project integrates CI/CD, container orchestration,
GitOps, observability and recovery engineering.

## Technology Stack

| Technology | Purpose |
|---|---|
| AWS EC2 | Cloud infrastructure |
| AWS ECR | Container registry |
| Jenkins | CI/CD pipeline |
| Docker | Containerization |
| Kubernetes / K3s | Container orchestration |
| Helm | Kubernetes packaging |
| Argo CD | GitOps deployment |
| Prometheus | Metrics and alerting |
| Grafana | Monitoring dashboards |
| Python | Application and recovery engine |
| Gitleaks | Secret detection |
| Pytest | Automated testing |

## Architecture

```mermaid
flowchart TD
    A[Developer] --> B[GitHub]
    B --> C[Jenkins]
    C --> D[Application Tests]
    D --> E[Docker Build]
    E --> F[AWS ECR]
    B --> G[Argo CD]
    G --> H[Kubernetes K3s]
    F --> H
    H --> I[SentinelOps Application]
    I --> J[Prometheus]
    J --> K[Grafana]
    J --> L[Alertmanager]
    L -. Planned validation .-> M[Recovery Engine]
    M -. Controlled remediation .-> H
```

## Verified Testing Results

Local validation performed on December 23, 2026:

- Application tests: 5 passed out of 5.
- Test execution time: 0.58 seconds.
- Git history: 13 commits scanned.
- Git history secret findings: 0.
- Python syntax compilation: passed.

These results describe a specific local test run,
not production performance guarantees.

## Getting Started

```bash
git clone https://github.com/dinesh-gurjar94/sentinelops.git
cd sentinelops
docker compose up --build
```

## Running Tests

```bash
pip install -r application/requirements.txt
pip install -r application/requirements-dev.txt
python -m pytest application/test_app.py -v
```

## Roadmap

- [ ] Automated GitHub Actions validation
- [ ] Container vulnerability scanning
- [ ] Recovery engine integration tests
- [ ] Kubernetes RBAC validation
- [ ] Automated rollback verification
- [ ] Terraform infrastructure automation
- [ ] Stable versioned release

## Contributing

Contributions, bug reports and feature suggestions
are welcome.

See CONTRIBUTING.md and SECURITY.md.

## Maintainer

Dinesh Gurjar

## License

MIT License

## Disclaimer

SentinelOps is under active development.
Validate all security and recovery controls before
using this project in production.
