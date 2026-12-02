# Banking AIOps — End-to-End Agentic RAG on GCP

## Project overview

This project aims to build a secure, role-aware Agentic RAG application for banking IT Operations using Google Cloud Platform (GCP), Google Agent Development Kit (ADK), and Keycloak. The application will support incident diagnosis and operational knowledge retrieval using synthetic banking data.

## 1. Identity and Access Management (IAM)

### 1.1 Docker deployment
Keycloak was deployed locally using a prebuilt Docker image to create a container. Docker provides dependency isolation, portability and reproducibility.

| Component | Configuration |
|---|---|
| Container name | keycloak-aiops |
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
A dedicated realm, bank-aiops, was created to isolate application identities and authentication policies. The IT-Operations group was created to represent the initial department.

### 1.3 Role-Based Access Control (RBAC)
Three test user accounts were created, added to the IT Operations group, and individually assigned distinct business roles.

| Business role | Keycloak role |
|---|---|
| Site Reliability Engineer | aiops-sre |
| IT Production Support Engineer | aiops-support |
| IT Operations Manager | aiops-manager |

Users should retain the default realm role, default-roles-bank-aiops. Individual business role assignments support least privilege and separation of duties. Personal names and credentials are excluded from this documentation.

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
The verification command should return the interpreter inside .venv. Virtual environment creation and activation remain to be confirmed, as does Google ADK compatibility.

Add the following to .gitignore before committing:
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

### Project status
The IAM foundation has been configured locally. Python environment setup is in progress. The RAG pipeline, Google ADK integration, GCP deployment and production security controls are not yet implemented. This README will be updated progressively as each implementation step is completed and verified.

## 3. Google ADK installation

**Progress update:** The original sections above are retained as historical implementation notes. Virtual environment activation and ADK installation were subsequently reported complete. The exact ADK version and a successful agent execution have not yet been independently confirmed from terminal output.

Google Agent Development Kit (ADK) provides the framework for developing and orchestrating AI agents. The project will initially run locally, before cloud deployment.

From the repository root, activate the virtual environment and install ADK:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install google-adk
adk --version
python -m pip freeze | Set-Content -Encoding utf8 requirements.txt
```

The installation and dependency export were reported complete. `requirements.txt` records the installed dependencies for reproducibility. Verify the file and installed version before committing.

## 4. Google Cloud Platform configuration

### 4.1 Local Google Cloud CLI

The Google Cloud CLI allows the local development environment to interact with GCP services without deploying the application to the cloud.

```powershell
gcloud --version
```

The observed Google Cloud SDK version was `588.0.0`.

### 4.2 Project selection

An existing GCP test project was selected. Use your own project ID when reproducing this setup. The actual project identifier is intentionally omitted from this public documentation.

```powershell
$ProjectId = "YOUR_PROJECT_ID"
gcloud config set project $ProjectId
gcloud config get-value project
```

The active project was verified in the local CLI.

### 4.3 Billing verification

```powershell
gcloud billing projects describe $ProjectId
```

The observed result was `billingEnabled: true`. Billing account identifiers are excluded from this documentation. Enabled billing permits chargeable API usage; it does not imply that any application has been deployed.

### 4.4 Vertex AI API

Vertex AI provides access to Gemini models for the ADK agent. The API service identifier is `aiplatform.googleapis.com` (displayed as Agent Platform API in the observed service listing).

Enable it if it is not already enabled:

```powershell
gcloud services enable aiplatform.googleapis.com --project=$ProjectId
```

The API was confirmed enabled in the existing project. A new enablement operation was not independently confirmed.

List all enabled services:

```powershell
gcloud services list --enabled --project=$ProjectId
```

Check Vertex AI specifically:

```powershell
gcloud services list --enabled --project=$ProjectId --filter="config.name=aiplatform.googleapis.com"
```

The observed service inventory also included Cloud Logging, Cloud Monitoring, Cloud Trace, Cloud Storage, BigQuery and Service Usage, among others. These were existing enabled services; their presence does not establish that this application uses them or that resources were provisioned for it.

### 4.5 Local authentication and Application Default Credentials (ADC)

CLI authentication and application authentication are distinct. ADC allows the local ADK application to obtain Google Cloud credentials without embedding service account keys in source code.

The following setup commands were provided during implementation:

```powershell
gcloud auth login
gcloud auth application-default login
gcloud auth application-default set-quota-project $ProjectId
```

Verify the active CLI account and ADC token generation without displaying the token:

```powershell
gcloud auth list
gcloud auth application-default print-access-token --quiet > $null
$LASTEXITCODE
```

Expected exit code: `0`. Successful ADC verification output has not yet been recorded. Local user credentials are for development; production workloads should use dedicated workload identities and least-privilege IAM permissions.

### 4.6 Region and cost management

Paris (`europe-west9`) was selected as the intended Vertex AI location. Availability of the selected model in that location must be validated through an actual model request. Region selection alone does not establish regulatory compliance or data residency guarantees.

The application is being developed locally first. No project-specific cloud deployment or storage bucket creation has been confirmed.

At the end of development sessions, inspect any billable resources created for this application, stop local processes when no longer needed, and remove unnecessary cloud resources only after confirming ownership and obtaining approval. Do not delete unrelated resources in the existing GCP project. Disabling an API does not necessarily stop charges for existing resources. Budget alerts are not hard spending limits.

## 5. Local ADK agent configuration with Vertex AI

### 5.1 Proposed local project structure

```text
repository/
├── .venv/
├── .gitignore
├── README.md
├── requirements.txt
└── banking_aiops_agent/
    ├── __init__.py
    ├── agent.py
    └── .env
```

The following configuration was prepared during the implementation session. File contents and successful model execution remain to be verified.

### 5.2 Environment configuration

Create `banking_aiops_agent/.env` locally:

```dotenv
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
GOOGLE_CLOUD_LOCATION=europe-west9
```

Do not commit `.env` files or credentials.

### 5.3 Initial agent

`banking_aiops_agent/__init__.py`:

```python
from . import agent
```

`banking_aiops_agent/agent.py` (initial reference implementation):

```python
from google.adk.agents import Agent

root_agent = Agent(
    name="banking_aiops_agent",
    model="gemini-2.5-flash",
    description="AI assistant for banking IT operations.",
    instruction="""
    Assist IT Operations with synthetic banking logs.
    Explain potential incidents and recommend diagnostic steps.
    Do not invent evidence or request confidential customer data.
    Do not execute remediation actions.
    Communicate uncertainty clearly.
    """,
)
```

Run the local ADK development interface from the repository root:

```powershell
adk web
```

Open http://localhost:8000/ and test the agent with synthetic data only. 

## 6. Elasticsearch — secure banking data infrastructure

### 6.1 Technology selection

Elasticsearch is the planned retrieval engine for banking logs, incident reports and operational runbooks. It supports full-text BM25 search, vector search and metadata filtering. BM25 retrieval has been verified; metadata filtering has been implemented but its test output is pending. Hybrid retrieval, embeddings and document-level authorization remain planned.

### 6.2 Docker environment and deployment

Docker Desktop runs the Linux container engine on Windows. Verify the engine and existing containers:

```powershell
docker info
docker ps -a
docker start keycloak-aiops
```

If Docker Desktop is not running, start it from the Windows Start menu before executing Docker commands.

| Component | Configuration |
|---|---|
| Elasticsearch | 9.5.7 |
| Container | banking-elasticsearch |
| License | Basic |
| Discovery | Single node |
| JVM heap | 512 MB |
| Container memory limit | 1536 MB |
| Host endpoint | https://127.0.0.1:9200 |
| Persistent data volume | banking-es-data |

```powershell
docker pull docker.elastic.co/elasticsearch/elasticsearch:9.5.7
docker volume create banking-es-data
docker volume ls
docker run -d `
  --name banking-elasticsearch `
  -p 127.0.0.1:9200:9200 `
  --memory=1536m `
  -e "discovery.type=single-node" `
  -e "xpack.security.enabled=true" `
  -e "xpack.security.autoconfiguration.enabled=true" `
  -e "ES_JAVA_OPTS=-Xms512m -Xmx512m" `
  -v banking-es-data:/usr/share/elasticsearch/data `
  docker.elastic.co/elasticsearch/elasticsearch:9.5.7
```

This is the original container creation procedure, not a complete TLS-enabled recreation procedure. Do not repeat `docker run` if the named container already exists. Use `docker start banking-elasticsearch` for a stopped container.

```powershell
docker ps --filter "name=banking-elasticsearch"
docker logs --tail 40 banking-elasticsearch
```

The localhost binding restricts the published host port to loopback. It does not replace authentication or isolation between containers.

### 6.3 Initial security diagnosis

The initial HTTP request returned `401 Unauthorized`, confirming authentication enforcement. HTTPS initially failed, and inspection showed that automatic TLS setup had not created certificates. The precise reason automatic configuration was skipped was not established.

```powershell
curl.exe -i http://127.0.0.1:9200
docker exec banking-elasticsearch ls -l /usr/share/elasticsearch/config/certs
docker exec banking-elasticsearch cat /usr/share/elasticsearch/config/elasticsearch.yml
```

Manual TLS configuration was selected without recreating the container or deleting its data.

### 6.4 Certificate Authority and server certificates

TLS protects application-to-Elasticsearch communication through encryption, integrity protection and server identity verification.

```powershell
docker exec banking-elasticsearch mkdir -p /usr/share/elasticsearch/config/certs
docker exec -it banking-elasticsearch /usr/share/elasticsearch/bin/elasticsearch-certutil ca --pem --out /tmp/banking-ca.zip
docker exec banking-elasticsearch unzip /tmp/banking-ca.zip -d /tmp/banking-ca
docker exec -it banking-elasticsearch /usr/share/elasticsearch/bin/elasticsearch-certutil cert `
  --name banking-elasticsearch `
  --dns localhost,banking-elasticsearch `
  --ip 127.0.0.1 `
  --ca-cert /tmp/banking-ca/ca/ca.crt `
  --ca-key /tmp/banking-ca/ca/ca.key `
  --pem `
  --out /tmp/banking-es-cert.zip
```

Install the server certificate, private key and public CA certificate:

```powershell
docker exec banking-elasticsearch unzip /tmp/banking-es-cert.zip -d /tmp/banking-es-cert
docker exec banking-elasticsearch cp /tmp/banking-es-cert/banking-elasticsearch/banking-elasticsearch.crt /usr/share/elasticsearch/config/certs/
docker exec banking-elasticsearch cp /tmp/banking-es-cert/banking-elasticsearch/banking-elasticsearch.key /usr/share/elasticsearch/config/certs/
docker exec banking-elasticsearch cp /tmp/banking-ca/ca/ca.crt /usr/share/elasticsearch/config/certs/
docker exec banking-elasticsearch chmod 600 /usr/share/elasticsearch/config/certs/banking-elasticsearch.key
docker exec banking-elasticsearch ls -l /usr/share/elasticsearch/config/certs
```

| File | Purpose |
|---|---|
| ca.crt | Public CA certificate used to verify server trust |
| ca.key | Private CA signing key; must be protected and kept outside the runtime |
| banking-elasticsearch.crt | Server certificate identifying Elasticsearch |
| banking-elasticsearch.key | Server private key; verified permissions 600 |

All three runtime certificate files were verified. The CA private key was not copied into the runtime certificate directory, but temporary CA and server-key archives and extracted files remain to be securely backed up and removed. Never commit private keys.

### 6.5 Enable HTTP TLS

Back up the existing configuration:

```powershell
docker exec banking-elasticsearch cp /usr/share/elasticsearch/config/elasticsearch.yml /usr/share/elasticsearch/config/elasticsearch.yml.bak
```

Append the following settings once:

```powershell
@'
xpack.security.http.ssl.enabled: true
xpack.security.http.ssl.key: certs/banking-elasticsearch.key
xpack.security.http.ssl.certificate: certs/banking-elasticsearch.crt
'@ | docker exec -i banking-elasticsearch sh -c 'cat >> /usr/share/elasticsearch/config/elasticsearch.yml'
```

Verified configuration:

```yaml
cluster.name: "docker-cluster"
network.host: 0.0.0.0
xpack.security.http.ssl.enabled: true
xpack.security.http.ssl.key: certs/banking-elasticsearch.key
xpack.security.http.ssl.certificate: certs/banking-elasticsearch.crt
```

```powershell
docker exec banking-elasticsearch cat /usr/share/elasticsearch/config/elasticsearch.yml
docker restart banking-elasticsearch
docker logs --tail 40 banking-elasticsearch
```

The first HTTPS test failed while the container was still starting. Once the logs confirmed startup, the diagnostic request below returned HTTP 401:

```powershell
curl.exe -k -i https://127.0.0.1:9200
```

`-k` bypasses certificate verification and was used only for diagnosis, not for normal application connections.

### 6.6 Verify CA trust from Windows

Create a certificate directory outside the repository and copy only the public CA certificate:

```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\banking-aiops-certs"
docker cp banking-elasticsearch:/usr/share/elasticsearch/config/certs/ca.crt "$env:USERPROFILE\banking-aiops-certs\ca.crt"
curl.exe --cacert "$env:USERPROFILE\banking-aiops-certs\ca.crt" -i https://127.0.0.1:9200
```

Windows Schannel reported an unknown revocation status. The local certificate infrastructure does not have a verified revocation service. The following local-development workaround retained certificate and hostname/IP verification while tolerating unavailable revocation information:

```powershell
curl.exe --ssl-revoke-best-effort --cacert "$env:USERPROFILE\banking-aiops-certs\ca.crt" -i https://127.0.0.1:9200
```

Observed result: `HTTP/1.1 401 Unauthorized`. Production requires managed certificate issuance, rotation and appropriate revocation policies.

### 6.7 Administrator authentication

Generate the built-in administrator password:

```powershell
docker exec -it banking-elasticsearch /usr/share/elasticsearch/bin/elasticsearch-reset-password -u elastic --url https://localhost:9200
```

Store the password securely. Test authentication using an interactive password prompt:

```powershell
curl.exe --ssl-revoke-best-effort --cacert "$env:USERPROFILE\banking-aiops-certs\ca.crt" -u elastic -i https://127.0.0.1:9200
```

Observed result: `HTTP/1.1 200 OK`, with Elasticsearch version 9.5.7. A subsequent incorrect authentication attempt returned 401; retrying succeeded. Passwords are excluded from documentation and command arguments.

The `elastic` superuser is reserved for administration. The future MCP service must use a restricted API key rather than administrator credentials.

### 6.8 Cluster health verification

```powershell
curl.exe --ssl-revoke-best-effort --cacert "$env:USERPROFILE\banking-aiops-certs\ca.crt" -u elastic "https://127.0.0.1:9200/_cluster/health?pretty"
```

| Metric | Verified result |
|---|---|
| Cluster status | GREEN |
| Nodes / data nodes | 1 / 1 |
| Active primary shards | 3 |
| Active shards | 3 |
| Unassigned shards | 0 |
| Pending tasks | 0 |
| Active shard percentage | 100% |
| Timed out | false |

A green single-node cluster confirms shard allocation, not high availability or production readiness.

### 6.9 Current storage architecture

```mermaid
flowchart TD
    A["Elasticsearch container<br/>banking-elasticsearch"]
    A --> B["Data volume<br/>banking-es-data"]
    A --> C["Configuration and TLS<br/>Certificates and settings"]
    B --> D["Persistent — verified"]
    C --> E["Configuration volume: banking-es-config — verified"]
    style D fill:#dcfce7,stroke:#16a34a,color:#14532d
    style E fill:#dcfce7,stroke:#16a34a,color:#14532d
```

Verify the volume mount:

```powershell
docker inspect banking-elasticsearch --format '{{json .Mounts}}' | ConvertFrom-Json | Format-Table Type, Name, Source, Destination -AutoSize
```

| Property | Verified result |
|---|---|
| Type | volume |
| Name | banking-es-data |
| Source | /var/lib/docker/volumes/banking-es-data/_data |
| Destination | /usr/share/elasticsearch/data |

The data volume has an independent lifecycle and survives container removal if the volume is retained. A volume is not a backup; recovery testing and snapshots remain pending. The configuration and TLS files were subsequently migrated to the persistent `banking-es-config` volume. Both mounts and cluster health were verified after container recreation; see Section 8.

The following configuration backup commands were proposed; completion has not been confirmed:

```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\banking-aiops-certs\elasticsearch-config"
docker cp banking-elasticsearch:/usr/share/elasticsearch/config/elasticsearch.yml "$env:USERPROFILE\banking-aiops-certs\elasticsearch-config\elasticsearch.yml"
Get-Content "$env:USERPROFILE\banking-aiops-certs\elasticsearch-config\elasticsearch.yml"
```

### 6.10 HTTP TLS versus transport TLS

| Layer | Port | Purpose | Status |
|---|---|---|---|
| HTTP TLS | 9200 | Client-to-Elasticsearch communication | Verified |
| Transport TLS | 9300 | Node-to-node communication | Pending |

The startup logs warned that transport SSL was not enabled. The current single-node development cluster started successfully, but transport TLS must be addressed before production deployment.

### 6.11 Planned retrieval integration

```mermaid
flowchart TD
    A["Google ADK agents"] --> B["Agent Gateway"]
    B --> C["Private Banking MCP server"]
    C -->|"HTTPS + restricted API key"| D["Elasticsearch"]
    D --> E["Banking logs"]
    D --> F["Incident reports"]
    D --> G["Operational runbooks"]
```

This is the target architecture, not a deployed integration. Keycloak identities and backend authorization policies will restrict retrieval by role, application, environment and classification. Elasticsearch Basic does not provide the paid native document-level security feature; the backend/MCP must enforce document authorization before retrieval, with restricted service credentials and no direct employee access to Elasticsearch.

## 7. Updated implementation status

Latest verified state supersedes the historical status in Sections 1 and 2 where applicable.

- [x] Local Keycloak deployment, realm and test role assignments
- [x] Python virtual environment and ADK installation (reported complete)
- [x] GCP project selection and billing verification
- [x] Vertex AI API confirmed enabled
- [ ] Verify ADC and successful local ADK model execution
- [ ] Verify MFA enforcement and implement application SSO
- [x] Elasticsearch Docker deployment and persistent data volume
- [x] HTTP TLS and CA trust verification with local best-effort revocation
- [x] Administrator authentication and GREEN cluster health
- [x] Persistent configuration and TLS certificate volume verified
- [ ] Secure CA key backup and temporary key cleanup
- [ ] Transport TLS and recovery testing
- [x] Synthetic banking data, three index mappings and ingestion verified
- [x] Separate create-only ingestion and read-only retrieval API keys; permitted operations verified
- [ ] Rotate exposed retrieval key and verify denied operations
- [ ] Private MCP server
- [x] Initial BM25 retrieval test passed
- [x] Metadata filtering implemented (test output pending)
- [ ] Correlated log generation and explicit chunking
- [ ] Embedding service execution, vector indexing, hybrid retrieval, re-ranking and evaluation
- [ ] RBAC/ABAC authorization and negative access tests
- [ ] ADK multi-agent orchestration, Agent Gateway and governance controls
- [ ] Audit, observability, human oversight and security testing
- [ ] GCP deployment and production hardening

The current infrastructure is a local development foundation, not a production banking system. Only synthetic banking data should be used. No personal names, credentials, billing identifiers or private keys belong in this repository.


## 8. Persistent Elasticsearch configuration

The original container was stopped and retained as `banking-elasticsearch-old`. Its configuration was copied into a dedicated named volume using a temporary migration container. The replacement container uses the original data volume and the new configuration volume.

| Volume | Mount destination | Status |
|---|---|---|
| `banking-es-data` | `/usr/share/elasticsearch/data` | Verified |
| `banking-es-config` | `/usr/share/elasticsearch/config` | Verified |

```powershell
docker inspect banking-elasticsearch --format '{{json .Mounts}}' | ConvertFrom-Json | Format-Table Type, Name, Destination -AutoSize
```

HTTPS authentication, GREEN cluster health and the unchanged cluster UUID were verified after recreation. The current container uses a 60-second stop timeout and disables security autoconfiguration because TLS is manually configured. Never start the old and new containers simultaneously against the same data volume. Named volumes are not backups. Secure CA-key storage, temporary archive cleanup, transport TLS and recovery testing remain pending.

## 9. Database identities and separation of duties

The ingestion pipeline and retrieval backend use separate Elasticsearch API keys. The `elastic` superuser is reserved for administration, including index mapping and API-key management.

| Identity | Privilege | Scope |
|---|---|---|
| `elastic` | Administrative | Cluster administration only |
| `banking-ingestion` | `create_doc` | Three banking indices |
| `banking-retrieval` | `read` | Three banking indices |

Both service keys were configured with a 30-day expiration and no cluster privileges. The ingestion key successfully created documents; the retrieval key successfully searched all three indices. Negative permission tests remain pending. The retrieval key was inadvertently exposed during testing; revocation and replacement are required and completion has not been confirmed. No key material is included here.

### 9.1 API-key creation procedure

Run from PowerShell as an administrator, once for each required identity. Use `create_doc` for ingestion and `read` for retrieval. The example creates the retrieval identity; do not create unnecessary duplicate keys.

```powershell
$body = @'
{
  "name": "banking-retrieval",
  "expiration": "30d",
  "role_descriptors": {
    "banking_retrieval_role": {
      "cluster": [],
      "indices": [{
        "names": ["banking-logs", "banking-incidents", "banking-runbooks"],
        "privileges": ["read"]
      }]
    }
  }
}
'@
$body | curl.exe --ssl-revoke-best-effort `
  --cacert "$env:USERPROFILE\banking-aiops-certs\ca.crt" `
  -u elastic -X POST "https://127.0.0.1:9200/_security/api_key" `
  -H "Content-Type: application/json" --data-binary "@-"
```

Store the returned encoded credential securely; Base64 encoding is not encryption. The root `.env` is local development configuration only:

```dotenv
ELASTICSEARCH_URL=https://127.0.0.1:9200
ELASTICSEARCH_INGESTION_API_KEY=YOUR_INGESTION_KEY
ELASTICSEARCH_RETRIEVAL_API_KEY=YOUR_RETRIEVAL_KEY
ELASTICSEARCH_CA_CERT=C:/Users/YOUR_USER/banking-aiops-certs/ca.crt
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
GOOGLE_CLOUD_LOCATION=europe-west9
EMBEDDING_MODEL=gemini-embedding-001
EMBEDDING_DIMENSIONS=768
```

```powershell
# From repository root
 git check-ignore .env
 git ls-files -- .env
```

The second command must return nothing. Production should use managed secrets and dedicated workload identities. Gateway authorization and database permissions are complementary: the gateway controls access to services, while Elasticsearch limits database operations. A read-only key cannot by itself enforce employee-specific document access.

## 10. Banking data model and ingestion

Three indices were created with strict dynamic mappings, one primary shard and zero replicas for local development. The administrator creates mappings; the ingestion service creates documents only.

| Index | Document identity | Main searchable content |
|---|---|---|
| `banking-logs` | `log_id` | `message`, operational error metadata |
| `banking-incidents` | `incident_id` | `title`, `description`, `root_cause`, `resolution`, `business_impact` |
| `banking-runbooks` | `runbook_id` | `title`, `description`, `symptoms`, `diagnostic_steps`, `resolution_steps` |

Common keyword metadata includes `application_id`, `environment`, `department`, `classification`. Logs additionally contain timestamp, severity, service, host, error code and trace ID. Incidents contain status, affected services, related document IDs and resolution timing. Runbooks contain risk level, authorized roles, approval status, version, owner, review dates and approval requirements. These attributes support future governance enforcement but do not implement it.

### 10.1 Synthetic data generation

The initial generator creates 100 reproducible synthetic events (random seed 42), across payment, transfer, authentication, core banking, mobile banking and card services. Each event has a unique log ID and trace ID. A separate generator creates one historical payment incident and one synthetic approved runbook. Historical root causes are diagnostic hypotheses, not proof of the current incident's cause. The historical incident intentionally has no direct links to later log events.

### 10.2 Ingestion procedure

Install dependencies in the virtual environment:

```powershell
python -m pip install "elasticsearch>=9,<10" python-dotenv
```

The ingestion script reads JSONL files, uses HTTPS with explicit CA verification, and submits bulk `create` operations with deterministic document IDs. The initial version ingested logs; the current version ingests incidents and runbooks only, avoiding reinsertion of the existing logs. Re-running create operations for existing IDs can return HTTP 409 conflicts. The script reports successful and failed documents and exits nonzero on bulk errors.

```powershell
# From repository root
python scripts/generate_synthetic_data.py
python scripts/generate_operational_knowledge.py
# Current ingestion script targets incidents and runbooks
python scripts/ingest_data.py
```

Verified initial log ingestion: **100 successful, 0 failed**. Subsequent BM25 output confirms the presence of `INC-PAY-001` and `RB-PAY-001`. Exact final index counts have not been independently recorded; expected counts are 100 logs, one incident and one runbook.

Verify with administrator authentication at `https://localhost:9200/_cat/indices/banking-*?v` or the individual index `_count` endpoints. The public CA was imported into the Windows current-user trusted root store for browser testing; its private signing key must be protected.

## 11. BM25 keyword retrieval

Elasticsearch's default BM25 similarity ranks text using term frequency, inverse document frequency and document length normalization. The retrieval script uses `multi_match` with `best_fields` and initial field boosts:

| Index | Fields and boosts |
|---|---|
| Logs | `message^3` |
| Incidents | `title^3`, `description^2`, `root_cause^3`, `resolution`, `business_impact` |
| Runbooks | `title^3`, `description^2`, `symptoms^3`, `diagnostic_steps`, `resolution_steps` |

The boosts are initial engineering choices, not tuned evaluation results. The query `payment database connection pool exhausted` returned:

| Index | Retrieved IDs | BM25 score |
|---|---|---|
| Logs | LOG-000020, LOG-000028, LOG-000030 | 30.83923 each |
| Incidents | INC-PAY-001 | 3.4521852 |
| Runbooks | RB-PAY-001 | 2.589139 |

All five results were relevant to the test query. Raw scores from different indices are not directly comparable. This is a smoke test, not a statistically meaningful retrieval benchmark.

## 12. Metadata filtering

The initial BM25 test returned both production and staging logs. Structured filtering was added to restrict eligible documents independently of lexical relevance.

```python
filters = {
    "application_id": "APP-PAY-001",
    "environment": "production",
    "department": "IT Operations",
    "classification": ["internal", "restricted"],
}
```

`build_metadata_filters()` validates supported field names and values, constructing `term` clauses for single values and `terms` clauses for lists. `bm25_search()` combines `multi_match` in `bool.must` with structured conditions in `bool.filter`. `validate_results()` checks returned metadata. The local test requires nonempty results for each index and checks the requested metadata.

Metadata filters improve contextual relevance and support data minimization. The current filters are optional and hardcoded in the local test; they are not authenticated authorization policies. In the future, the trusted MCP backend must derive mandatory filters from verified Keycloak identities and policy decisions, fail closed, and apply them to both lexical and vector retrieval. Runbook-specific authorization and approval rules must also be enforced. The model must not be allowed to override these restrictions.

```powershell
python scripts/bm25_retrieval.py
```

The updated filtering code was provided; successful execution output remains unconfirmed. Expected behavior: staging documents excluded, production payment evidence retained, and metadata validation passed.

## 13. Project structure and script responsibilities

```text
repository/
├── .env                         # Local secrets; never commit
├── .gitignore
├── README.md
├── requirements.txt
├── banking_aiops_agent/          # Initial ADK agent
├── data/
│   └── synthetic/
│       ├── banking_logs.jsonl
│       ├── banking_incidents.jsonl
│       └── banking_runbooks.jsonl
├── scripts/
│   ├── generate_synthetic_data.py
│   ├── generate_operational_knowledge.py
│   ├── ingest_data.py
│   ├── bm25_retrieval.py
│   └── embedding_service.py      # Prepared; execution unconfirmed
└── tests/                        # Automated tests planned
```

| Script | Responsibility | Status |
|---|---|---|
| `generate_synthetic_data.py` | Generate reproducible synthetic banking log events | Verified |
| `generate_operational_knowledge.py` | Generate historical incident and runbook JSONL files | Reported complete; documents retrieved |
| `ingest_data.py` | Secure bulk create-only ingestion with deterministic IDs and error reporting | Log ingestion verified; incident/runbook presence verified |
| `bm25_retrieval.py` | Read-only lexical retrieval, field boosting, metadata filter construction and validation | Initial search verified; filtered test pending |
| `embedding_service.py` | Proposed Vertex AI document/query embedding functions, dimension validation and L2 normalization | Code provided; not confirmed executed |
| `chunking_service.py` | Future contextual chunk construction and metadata inheritance | Planned; not created |

## 14. Current and target retrieval architecture

```mermaid
flowchart TD
    A[Synthetic JSONL generation] --> B[Ingestion script]
    B -->|Create-only API key| C[(Elasticsearch)]
    D[Local BM25 retrieval script] -->|Read-only API key + metadata filters| C
    E[Future Keycloak and API Gateway] -.-> F[Future ADK and Agent Gateway]
    F -.-> G[Future private MCP and RBAC/ABAC]
    G -.->|Mandatory filters + read-only key| C
```

The solid paths represent the local implementation (filtered retrieval test pending). Dashed paths are planned integrations.

## 15. Next development session: chunking before embeddings

Individual log events currently serve as document boundaries. Explicit contextual chunking has not been implemented. The current generator assigns unique trace IDs, so it cannot yet validate trace-based grouping. Preserve raw events and generate correlated synthetic sequences with shared trace IDs. Group related events by trace or bounded time windows, maintaining application, environment, classification and authorization boundaries. Retain original event IDs for evidence traceability. Short incident reports and runbooks can use whole-document embeddings; longer runbooks should be split by meaningful sections.

After chunking, validate Vertex AI connectivity using one synthetic text. The proposed model is `gemini-embedding-001`, with 768 dimensions and separate `RETRIEVAL_DOCUMENT` and `RETRIEVAL_QUERY` task types. Paris-region availability, SDK setup and ADC execution remain unverified. Bulk embeddings, dense vector mappings, vector indexing, RRF hybrid retrieval, re-ranking and evaluation remain pending. Keep ingestion and retrieval privileges separate; design a dedicated restricted embedding-write workflow rather than grant write access to the retrieval key.
