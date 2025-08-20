import os
from elasticsearch import Elasticsearch, helpers

ES = Elasticsearch(os.getenv("ELASTIC_URL", "http://localhost:9200"))
INDEX = os.getenv("ELASTIC_INDEX", "events-v1")

def bulk_index(events: list[dict]) -> tuple[int, list]:
    actions = (
        {"_op_type": "index", "_index": INDEX, "_id": e["id"], "_source": e}
        for e in events
    )
    ok, errors = helpers.bulk(ES, actions, request_timeout=60)
    return ok, errors
