import os
from typing import Optional
from fastapi import FastAPI, Query
from pydantic import BaseModel
from elasticsearch import Elasticsearch
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response

ES = Elasticsearch(os.getenv("ELASTIC_URL", "http://localhost:9200"))
INDEX = os.getenv("ELASTIC_INDEX", "events-v1")

app = FastAPI(title="Search API", version="1.0.0")

REQS = Counter("search_requests_total", "Search requests", ["endpoint"])
LAT = Histogram("search_latency_seconds", "Search latency", ["endpoint"])

class SearchResponse(BaseModel):
    total: int
    items: list

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/health")
def health():
    ok = ES.ping()
    return {"ok": bool(ok)}

@app.get("/search", response_model=SearchResponse)
def search(
    q: str = Query("", description="texto livre"),
    status: Optional[str] = None,
    category: Optional[str] = None,
    city: Optional[str] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
    from_: int = Query(0, alias="from"),
    size: int = 20,
    sort: Optional[str] = Query(None, description="ex.: ts:desc, rank:desc")
):
    REQS.labels("search").inc()
    with LAT.labels("search").time():
        must = []
        if q:
            must.append({
                "multi_match": {
                    "query": q,
                    "fields": ["title^3", "title.auto^4", "description"],
                    "type": "best_fields"
                }
            })

        filters = []
        for f, v in (("status", status), ("category", category), ("city", city)):
            if v:
                filters.append({"term": {f: v}})

        range_q = {}
        if min_amount is not None: range_q["gte"] = min_amount
        if max_amount is not None: range_q["lte"] = max_amount
        if range_q: filters.append({"range": {"amount": range_q}})

        sort_clause = []
        if sort:
            field, order = sort.split(":")
            sort_clause.append({field: {"order": order}})
        else:
            sort_clause = [{"_score": "desc"}, {"ts": {"order": "desc"}}]

        body = {
            "query": {"bool": {"must": must or {"match_all": {}}, "filter": filters}},
            "from": from_,
            "size": size,
            "sort": sort_clause
        }
        res = ES.search(index=INDEX, body=body)
        hits = [{**h["_source"], "_score": h["_score"]} for h in res["hits"]["hits"]]
        return {"total": res["hits"]["total"]["value"], "items": hits}

@app.get("/agg")
def agg(field: str):
    REQS.labels("agg").inc()
    with LAT.labels("agg").time():
        res = ES.search(index=INDEX, body={
            "size": 0,
            "aggs": {"by_field": {"terms": {"field": f"{field}"}}}
        })
        buckets = res["aggregations"]["by_field"]["buckets"]
        return [{"key": b["key"], "count": b["doc_count"]} for b in buckets]

@app.get("/suggest")
def suggest(prefix: str):
    REQS.labels("suggest").inc()
    with LAT.labels("suggest").time():
        res = ES.search(index=INDEX, body={
            "query": {"match_phrase_prefix": {"title.auto": {"query": prefix}}},
            "_source": ["title"]
        })
        return [h["_source"]["title"] for h in res["hits"]["hits"]]
