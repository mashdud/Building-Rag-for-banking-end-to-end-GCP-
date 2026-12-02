
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from elasticsearch import Elasticsearch


# ==================================================
# 1. Environment configuration
# ==================================================

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")


# ==================================================
# 2. Secure Elasticsearch connection
# ==================================================

es = Elasticsearch(
    os.environ["ELASTICSEARCH_URL"],
    api_key=os.environ["ELASTICSEARCH_RETRIEVAL_API_KEY"],
    ca_certs=os.environ["ELASTICSEARCH_CA_CERT"],
    verify_certs=True,
    request_timeout=30,
)


# ==================================================
# 3. BM25 search fields and boosting
# ==================================================

SEARCH_FIELDS = {
    "banking-logs": [
        "message^3",
    ],
    "banking-incidents": [
        "title^3",
        "description^2",
        "root_cause^3",
        "resolution",
        "business_impact",
    ],
    "banking-runbooks": [
        "title^3",
        "description^2",
        "symptoms^3",
        "diagnostic_steps",
        "resolution_steps",
    ],
}


# ==================================================
# 4. Supported metadata filters
# ==================================================

ALLOWED_FILTERS = {
    "application_id",
    "environment",
    "department",
    "classification",
}


# ==================================================
# 5. Metadata filter construction
# ==================================================

def build_metadata_filters(filters):

    filter_clauses = []

    for field, value in (filters or {}).items():

        if field not in ALLOWED_FILTERS:
            raise ValueError(f"Unsupported filter: {field}")

        if isinstance(value, list):

            if not value or not all(
                isinstance(item, str) and item.strip()
                for item in value
            ):
                raise ValueError(f"Invalid filter values: {field}")

            filter_clauses.append({
                "terms": {
                    field: value
                }
            })

        elif isinstance(value, str) and value.strip():

            filter_clauses.append({
                "term": {
                    field: value
                }
            })

        else:
            raise ValueError(f"Invalid filter value: {field}")

    return filter_clauses


# ==================================================
# 6. BM25 retrieval with metadata filtering
# ==================================================

def bm25_search(query, index, top_k=5, filters=None):

    if index not in SEARCH_FIELDS:
        raise ValueError("Unsupported index")

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty")

    if not isinstance(top_k, int) or not 1 <= top_k <= 100:
        raise ValueError("top_k must be between 1 and 100")

    filter_clauses = build_metadata_filters(filters)

    response = es.search(
        index=index,
        size=top_k,
        query={
            "bool": {
                "must": [
                    {
                        "multi_match": {
                            "query": query,
                            "fields": SEARCH_FIELDS[index],
                            "type": "best_fields",
                        }
                    }
                ],
                "filter": filter_clauses,
            }
        },
    )

    return [
        {
            "index": hit["_index"],
            "id": hit["_id"],
            "score": hit["_score"],
            "document": hit["_source"],
        }
        for hit in response["hits"]["hits"]
    ]


# ==================================================
# 7. Metadata validation
# ==================================================

def validate_results(results, filters):

    for result in results:

        document = result["document"]

        for field, expected_value in filters.items():

            actual_value = document.get(field)

            if isinstance(expected_value, list):
                valid = actual_value in expected_value
            else:
                valid = actual_value == expected_value

            if not valid:
                raise ValueError(
                    f"Metadata validation failed: "
                    f"{result['id']} - {field}"
                )

    return True


# ==================================================
# 8. Local retrieval test
# ==================================================

if __name__ == "__main__":

    query = "payment database connection pool exhausted"

    # Simulated metadata permissions for local testing.
    # These are not authenticated employee permissions.

    filters = {
        "application_id": "APP-PAY-001",
        "environment": "production",
        "department": "IT Operations",
        "classification": [
            "internal",
            "restricted",
        ],
    }

    print("\n=== BM25 RETRIEVAL TEST ===")

    print(f"\nQuery: {query}")

    print("\nMetadata filters:")
    print(json.dumps(filters, indent=2))

    try:

        for index in SEARCH_FIELDS:

            print(f"\n--- {index} ---")

            results = bm25_search(
                query=query,
                index=index,
                top_k=3,
                filters=filters,
            )

            print(json.dumps(results, indent=2))

            print(f"\nDocuments retrieved: {len(results)}")

            if not results:
                raise RuntimeError(
                    f"Expected matching documents in {index}"
                )

            validate_results(results, filters)

            print("Metadata validation: PASSED")

        print("\n=== ALL RETRIEVAL TESTS PASSED ===")

    finally:
        es.close()
