"""Métriques Prometheus exposées sur /metrics."""
from prometheus_client import Counter, Gauge, Histogram

ORDERS_TOTAL = Counter(
    "orders_ingested_total", "Commandes traitées par le pipeline", ["status"]
)
INGEST_SECONDS = Histogram(
    "orders_ingestion_duration_seconds",
    "Durée de traitement d'une commande",
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5),
)
LAST_SUCCESS = Gauge(
    "pipeline_last_success_timestamp_seconds",
    "Horodatage (epoch) de la dernière commande traitée avec succès",
)
STORE_SIZE = Gauge("orders_store_size", "Commandes actuellement stockées")
