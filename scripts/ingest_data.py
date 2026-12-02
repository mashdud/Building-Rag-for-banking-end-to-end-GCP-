
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")

es = Elasticsearch(
    os.environ["ELASTICSEARCH_URL"],
    api_key=os.environ["ELASTICSEARCH_INGESTION_API_KEY"],
    ca_certs=os.environ["ELASTICSEARCH_CA_CERT"],
    verify_certs=True,
    request_timeout=30,
)

DATA_DIR = ROOT_DIR / "data" / "synthetic"

datasets = [
    {
        "file": "banking_incidents.jsonl",
        "index": "banking-incidents",
        "id_field": "incident_id",
    },
    {
        "file": "banking_runbooks.jsonl",
        "index": "banking-runbooks",
        "id_field": "runbook_id",
    },
]


def generate_actions(dataset):
    file_path = DATA_DIR / dataset["file"]

    with file_path.open("r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue

            document = json.loads(line)

            yield {
                "_op_type": "create",
                "_index": dataset["index"],
                "_id": document[dataset["id_field"]],
                "_source": document,
            }


total_errors = 0

try:
    for dataset in datasets:
        success, errors = bulk(
            es,
            generate_actions(dataset),
            chunk_size=100,
            raise_on_error=False,
        )

        print(f"\nIndex: {dataset['index']}")
        print(f"Successfully ingested: {success}")
        print(f"Failed documents: {len(errors)}")

        total_errors += len(errors)

        for error in errors[:5]:
            details = error.get("create", {})
            print("Document:", details.get("_id"))
            print("Status:", details.get("status"))

    if total_errors:
        raise SystemExit(1)

finally:
    es.close()
