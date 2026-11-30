# Cloud-Native Task API

![CI/CD](https://github.com/SidAhmed200/cloud-native-task-api/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.165-009688)
![Terraform](https://img.shields.io/badge/IaC-Terraform-7B42BC)
![Kubernetes](https://img.shields.io/badge/K8s-ready-326CE5)

A small but complete **cloud-native REST API**, built to practise the whole lifecycle of a backend service:
secure code, tests, containers, CI/CD, infrastructure as code, Kubernetes and observability.

## Architecture

```
                 GitHub Actions (CI/CD)
   lint → tests → PostgreSQL integration → Docker build → Trivy scan → push GHCR
                                                    │
                                                    ▼
 ┌────────────────────────────── AWS (Terraform) ──────────────────────────────┐
 │  ECR ──▶ ECS Fargate (2 tasks, circuit-breaker rollback) ──▶ RDS PostgreSQL │
 │               │   secrets injected from Secrets Manager (least-privilege IAM) │
 │               └──▶ CloudWatch Logs                                         │
 └─────────────────────────────────────────────────────────────────────────────┘
        or Kubernetes: Deployment + Service + HPA + probes + non-root pod
```

## Features

| Area | What is implemented |
|------|---------------------|
| **API** | FastAPI, SQLAlchemy 2.0, Pydantic v2; tasks CRUD with filtering and pagination |
| **Security** | bcrypt password hashing, JWT (expiry, signature check), **RBAC** (`user` / `admin`), object-level authorization (users can never see other users' tasks, which return a 404), startup refused if the JWT secret is weak or left at its default in production |
| **Tests** | 14 pytest tests, 97% coverage (coverage gate in CI); integration smoke test against a real PostgreSQL |
| **Container** | Multi-stage Dockerfile, non-root user, healthcheck; `docker compose` with PostgreSQL and Prometheus |
| **CI/CD** | GitHub Actions: ruff lint and format, tests, integration, Terraform and Kubernetes validation, Docker build, **Trivy** vulnerability scan, push to GitHub Container Registry |
| **IaC** | Terraform for AWS: ECR, ECS Fargate, RDS (encrypted, private), Secrets Manager, IAM, CloudWatch |
| **Kubernetes** | Deployment (liveness and readiness probes, resource limits, read-only root FS, dropped capabilities), Service, HPA, ConfigMap and Secret |
| **Observability** | Prometheus `/metrics` (request counter and latency histogram), structured logs, health endpoints |

## API

| Method | Endpoint | Auth |
|--------|----------|------|
| POST | `/auth/register` | – |
| POST | `/auth/token` (OAuth2 password flow) | – |
| GET | `/auth/me` | user |
| GET / POST | `/tasks` (`?status=todo&limit=50&offset=0`) | user |
| GET / PATCH / DELETE | `/tasks/{id}` | owner or admin |
| GET | `/admin/users`, `/admin/stats` | admin |
| GET | `/health/live`, `/health/ready`, `/metrics` | – |

Interactive docs: `http://localhost:8000/docs`

## Quick start

```bash
# Full stack: API + PostgreSQL + Prometheus
docker compose up --build
# API → http://localhost:8000/docs   Prometheus → http://localhost:9090

# Or locally with SQLite
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
pytest --cov=app
```

## Deploy

**AWS (Terraform)**

```bash
cd infra/terraform
terraform init
terraform apply                       # creates ECR, ECS, RDS, secrets…
# push the image to the ECR URL shown in the outputs, then:
terraform apply -var image_tag=<sha>
```

**Kubernetes**

```bash
kubectl create secret generic task-api-secrets \
  --from-literal=DATABASE_URL=... --from-literal=JWT_SECRET=...
kubectl apply -f k8s/configmap.yaml -f k8s/deployment.yaml -f k8s/service.yaml -f k8s/hpa.yaml
```

## Project structure

```
app/            FastAPI application (config, db, models, schemas, security, routers)
tests/          pytest suite
k8s/            Kubernetes manifests
infra/terraform AWS infrastructure
monitoring/     Prometheus configuration
.github/        CI/CD pipeline
```

Author: **Sid Ahmed Mekiri**, engineering student (Cloud Computing & Cybersecurity, ESILV)
