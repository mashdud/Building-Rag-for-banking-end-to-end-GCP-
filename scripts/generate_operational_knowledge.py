
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data" / "synthetic"

# Load previously generated logs
with (DATA_DIR / "banking_logs.jsonl").open(
    encoding="utf-8"
) as file:
    logs = [json.loads(line) for line in file if line.strip()]

# Identify related payment errors
related_logs = [
    log["log_id"]
    for log in logs
    if log["application_id"] == "APP-PAY-001"
    and log["environment"] == "production"
    and log["error_code"] == "DB_POOL_EXHAUSTED"
]

incident = {
    "incident_id": "INC-PAY-001",
    "title": "Payment database connection pool exhaustion",
    "description": (
        "Historical payment processing failure caused by "
        "database connection pool exhaustion."
    ),
    "application_id": "APP-PAY-001",
    "environment": "production",
    "department": "IT Operations",
    "classification": "restricted",
    "severity": "CRITICAL",
    "status": "resolved",
    "affected_services": ["payment-service"],
    "root_cause": (
        "Database connections were not released "
        "after transaction processing."
    ),
    "resolution": (
        "Corrected connection lifecycle management "
        "and validated connection pool recovery."
    ),
    "business_impact": "Payment processing delays and failures.",
    "created_at": "2026-11-15T09:00:00Z",
    "resolved_at": "2026-11-15T09:45:00Z",
    "resolution_time_minutes": 45,
    "related_log_ids": [],
    "related_runbook_ids": ["RB-PAY-001"],
}

runbook = {
    "runbook_id": "RB-PAY-001",
    "title": "Database connection pool exhaustion diagnosis",
    "description": (
        "Synthetic troubleshooting procedure for "
        "payment service connection pool failures."
    ),
    "application_id": "APP-PAY-001",
    "environment": "production",
    "department": "IT Operations",
    "classification": "restricted",
    "service": "payment-service",
    "symptoms": [
        "DB_POOL_EXHAUSTED",
        "Increased transaction latency",
        "Payment processing failures",
    ],
    "diagnostic_steps": [
        "Inspect database connection pool metrics.",
        "Check active and idle connections.",
        "Identify long-running transactions.",
        "Investigate potential connection leaks.",
    ],
    "resolution_steps": [
        "Escalate findings to the responsible engineer.",
        "Obtain approval before production changes.",
        "Correct connection lifecycle management.",
        "Validate payment service recovery.",
    ],
    "prerequisites": [
        "Authorized production access",
        "Incident ticket",
        "Monitoring access",
    ],
    "rollback_steps": [
        "Restore the previous approved configuration.",
        "Validate service health.",
        "Notify the incident manager.",
    ],
    "risk_level": "high",
    "requires_approval": True,
    "authorized_roles": [
        "aiops-sre",
        "aiops-support",
    ],
    "escalation_policy": (
        "Escalate production changes to the "
        "IT Operations Manager for approval."
    ),
    "owner": "IT Operations",
    "version": "1.0",
    "approval_status": "approved",
    "created_at": "2026-11-16T10:00:00Z",
    "updated_at": "2026-11-16T10:00:00Z",
    "review_due_at": "2027-05-16T10:00:00Z",
}

datasets = {
    "banking_incidents.jsonl": [incident],
    "banking_runbooks.jsonl": [runbook],
}

for filename, documents in datasets.items():
    with (DATA_DIR / filename).open(
        "w", encoding="utf-8"
    ) as file:
        for document in documents:
            file.write(json.dumps(document) + "\n")

    print(f"Generated {len(documents)} document(s): {filename}")

print(f"Matching current payment logs: {len(related_logs)}")
