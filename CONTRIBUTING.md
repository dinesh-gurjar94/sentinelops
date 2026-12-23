# Contributing to SentinelOps

Thank you for contributing to SentinelOps, an open-source DevSecOps and automated recovery project.

## Getting Started

1. Fork the repository.
2. Clone your fork.
3. Create a feature branch.
4. Install the required dependencies.
5. Implement and test your changes.
6. Submit a pull request.

## Development Standards

- Write clean and maintainable code.
- Include tests for new functionality.
- Never commit credentials or secrets.
- Document infrastructure changes.
- Follow least-privilege security principles.

## Running Tests

```bash
pip install -r application/requirements.txt
pip install -r application/requirements-dev.txt
python -m pytest application/test_app.py -v
```

## Reporting Issues

Include reproduction steps, expected behavior,
actual behavior and relevant redacted logs.

## Pull Requests

Describe the changes, testing performed,
security implications and rollback considerations.
