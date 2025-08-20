import os
import random
import argparse
from datetime import datetime, timedelta, timezone

from elasticsearch import Elasticsearch, helpers
from faker import Faker

ELASTIC_URL = os.getenv("ELASTIC_URL", "http://elasticsearch:9200")
INDEX = os.getenv("ELASTIC_INDEX", "events-v1")

fake = Faker("pt_BR")

CITIES = [
    ("Ribeirao Preto", -21.1775, -47.8103),
    ("Sao Paulo", -23.5505, -46.6333),
    ("Campinas", -22.9056, -47.0608),
    ("Belo Horizonte", -19.9167, -43.9345),
    ("Rio de Janeiro", -22.9068, -43.1729),
    ("Curitiba", -25.4284, -49.2733),
    ("Porto Alegre", -30.0346, -51.2177),
]
CATEGORIES = ["electronics", "fashion", "home", "grocery", "toys", "books", "sports"]
STATUSES = ["paid", "pending", "canceled", "refunded"]

def random_geo(lat, lon, radius_deg=0.2):
    return f"{lat + random.uniform(-radius_deg, radius_deg)},{lon + random.uniform(-radius_deg, radius_deg)}"

def gen_event(i: int):
    city, lat, lon = random.choice(CITIES)
    amount = round(random.uniform(20, 3000), 2)
    title = f"{fake.word().capitalize()} {random.choice(['premium','oficial','novo','original','pro'])}"
    desc = fake.sentence(nb_words=12)
    ts = datetime.now(timezone.utc) - timedelta(days=random.randint(0, 30),
                                                minutes=random.randint(0, 60*24))
    return {
        "id": f"evt_{i}_{fake.uuid4()}",
        "ts": ts.isoformat(),
        "source": random.choice(["orders", "cart", "refunds"]),
        "status": random.choices(STATUSES, weights=[70,20,7,3])[0],
        "amount": amount,
        "tags": random.sample(["promo","mobile","web","pix","boleto","credit"], k=random.randint(1,3)),
        "customer_id": f"c_{fake.random_int(min=100, max=999)}",
        "category": random.choice(CATEGORIES),
        "city": city,
        "geo": random_geo(lat, lon, 0.15),
        "title": title,
        "description": desc,
        "rank": round(random.uniform(0.0, 5.0), 2),
    }

def main(n: int, batch_size: int):
    es = Elasticsearch(ELASTIC_URL)
    assert es.ping(), f"Elasticsearch indisponível em {ELASTIC_URL}"
    def actions():
        for i in range(n):
            e = gen_event(i)
            yield {"_op_type": "index", "_index": INDEX, "_id": e["id"], "_source": e}
    helpers.bulk(es, actions(), chunk_size=batch_size, request_timeout=120)
    es.indices.refresh(index=INDEX)
    print(f"Seed concluído: {n} documentos em {INDEX}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=1000, help="quantidade de eventos")
    parser.add_argument("--batch", type=int, default=1000, help="tamanho do bulk")
    args = parser.parse_args()
    main(args.n, args.batch)
