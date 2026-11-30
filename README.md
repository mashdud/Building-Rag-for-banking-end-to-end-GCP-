# Banking AIOps — End-to-End Agentic RAG on GCP

## Project overview

This project aims to build a secure, role-aware Agentic RAG application for banking IT Operations using Google Cloud Platform (GCP), Google Agent Development Kit (ADK), and Keycloak. The application will support incident diagnosis and operational knowledge retrieval using synthetic banking data.

## 1. Identity and Access Management (IAM)

### 1.1 Docker deployment

Keycloak was deployed locally using a prebuilt Docker image to create a container. Docker provides dependency isolation, portability and reproducibility.

| Component | Configuration |
|---|---|
| Container name | `keycloak-aiops` |
| Keycloak version | 26.4.0 |
| Port | 8080 |
| Database | Embedded H2 |
| Mode | Development |

Verify the image reference and container:

```powershell
docker inspect keycloak-aiops --format '{{.Config.Image}}'
docker ps
docker logs --tail 100 keycloak-aiops
```

Restart the existing stopped container:

```powershell
docker start keycloak-aiops
```

Administration console: http://localhost:8080/admin/

The exact original image reference and container creation command remain to be confirmed. This development deployment is not suitable for production.

### 1.2 Realm and department configuration

A dedicated realm, `bank-aiops`, was created to isolate application identities and authentication policies. The `IT-Operations` group was created to represent the initial department.

### 1.3 Role-Based Access Control (RBAC)

Three test user accounts were created, added to the IT Operations group, and individually assigned distinct business roles.

| Business role | Keycloak role |
|---|---|
| Site Reliability Engineer | `aiops-sre` |
| IT Production Support Engineer | `aiops-support` |
| IT Operations Manager | `aiops-manager` |

Users should retain the default realm role, `default-roles-bank-aiops`. Individual business role assignments support least privilege and separation of duties. Personal names and credentials are excluded from this documentation.

### 1.4 Proposed document access policies

| Role | Intended access |
|---|---|
| SRE | Authorized infrastructure logs, monitoring data, incident reports and technical runbooks |
| Production Support | Authorized application logs, support tickets and troubleshooting guides |
| IT Operations Manager | SLA reports, operational KPIs and management reports |

These proposed policies are not yet implemented. The backend must enforce authorization before retrieval or tool execution; Keycloak role assignments alone do not restrict document access.

### 1.5 Implementation status

- [x] Deploy Keycloak in Docker
- [x] Create banking realm and IT Operations group
- [x] Create three test accounts and assign business roles
- [ ] Complete user credential configuration
- [ ] Verify MFA enforcement
- [ ] Configure OpenID Connect client and SSO integration
- [ ] Implement and test document-level authorization

## 2. Python development environment

The project uses Windows PowerShell. Python 3.13.14 was detected through the Windows Python launcher.

A virtual environment isolates project dependencies from the global Python installation.

```powershell
py --version
py -3.13 -m venv .venv
Test-Path .\.venv\Scripts\Activate.ps1
.\.venv\Scripts\Activate.ps1
python -c "import sys; print(sys.executable)"
```

The verification command should return the interpreter inside `.venv`. Virtual environment creation and activation remain to be confirmed, as does Google ADK compatibility.

Add the following to `.gitignore` before committing:

```gitignore
.venv/
venv/
.env
.env.*
!.env.example
__pycache__/
*.pyc
.pytest_cache/
```

Never commit credentials, tokens or personal information.

## Project status

The IAM foundation has been configured locally. Python environment setup is in progress. The RAG pipeline, Google ADK integration, GCP deployment and production security controls are not yet implemented. This README will be updated progressively as each implementation step is completed and verified.
