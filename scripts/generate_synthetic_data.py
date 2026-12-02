
import json
import random
from pathlib import Path
from datetime import datetime, timedelta, timezone

random.seed(42)

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "data" / "synthetic"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BASE_TIME = datetime(2026, 12, 1, tzinfo=timezone.utc)

applications = [
    {
        "application_id": "APP-PAY-001",
        "service": "payment-service",
        "error_code": "DB_POOL_EXHAUSTED",
        "message": "Database connection pool exhausted",
    },
    {
        "application_id": "APP-TRF-002",
        "service": "transfer-service",
        "error_code": "QUEUE_BACKLOG",
        "message": "Transfer message queue backlog exceeded threshold",
    },
    {
        "application_id": "APP-AUTH-003",
        "service": "authentication-service",
        "error_code": "IDP_TIMEOUT",
        "message": "Identity provider request timed out",
    },
    {
        "application_id": "APP-CORE-004",
        "service": "core-banking-service",
        "error_code": "DB_LOCK_TIMEOUT",
        "message": "Database transaction lock timeout",
    },
    {
        "application_id": "APP-MOB-005",
        "service": "mobile-banking-service",
        "error_code": "GATEWAY_FAILURE",
        "message": "API gateway upstream connection failed",
    },
    {
        "application_id": "APP-CARD-006",
        "service": "card-service",
        "error_code": "EXTERNAL_TIMEOUT",
        "message": "External card authorization service timed out",
    },
]

logs = []

for i in range(100):
    app = random.choice(applications)
    severity = random.choices(
        ["INFO", "WARN", "ERROR", "CRITICAL"],
        weights=[60, 20, 15, 5],
    )[0]

    is_error = severity in ["ERROR", "CRITICAL"]

    log = {
        "timestamp": (
            BASE_TIME + timedelta(seconds=i * 30)
        ).isoformat(),
        "log_id": f"LOG-{i + 1:06d}",
        "application_id": app["application_id"],
        "environment": random.choice(["production", "staging"]),
        "department": "IT Operations",
        "classification": random.choice(["internal", "restricted"]),
        "severity": severity,
        "service": app["service"],
        "host": f"synthetic-host-{random.randint(1, 5):02d}",
        "message": (
            app["message"] if is_error
            else "Service latency above threshold"
            if severity == "WARN"
            else "Service operation completed successfully"
        ),
        "error_code": app["error_code"] if is_error else "",
        "trace_id": f"TRACE-{i + 1:06d}",
    }

    logs.append(log)

output_file = OUTPUT_DIR / "banking_logs.jsonl"

with output_file.open("w", encoding="utf-8") as file:
    for log in logs:
        file.write(json.dumps(log) + "\n")

print(f"Generated {len(logs)} synthetic banking logs.")
print(f"Dataset saved to: {output_file}")
