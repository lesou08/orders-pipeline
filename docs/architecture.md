# Architecture

```mermaid
flowchart LR
  C[Clients] -->|POST /orders| A[API]
  A -->|commandes valides| S[(Stockage)]
  A -->|journaux JSON| L[Logs]
```

L'API applique les règles de `app/transform.py`. Le stockage est en mémoire (`STORE`) : il est perdu à chaque redémarrage. Les journaux sont écrits en JSON, une ligne par événement.

## Exploitation

**Démarrer l'API**

```bash
uvicorn app.main:app --reload            # en local, port 8000
docker compose up -d --build app         # en conteneur
```

Swagger UI : `/docs` ; contrat brut : `/openapi.json` ; métriques Prometheus : `/metrics`.

**Vérifier sa santé**

```bash
curl -fs http://localhost:8000/health
```

Réponse attendue : `{"status": "ok", "paused": false}`.

**Réagir à une réponse 503**

Le code `503` (`pipeline en pause`) signifie que l'ingestion est suspendue.

1. Confirmer l'état : `curl http://localhost:8000/health` (`"paused": true`).
2. Vérifier que la pause n'est plus nécessaire (maintenance terminée).
3. Relancer : `curl -X POST http://localhost:8000/admin/pause/false`.
4. Renvoyer une commande de test et vérifier le code `201`.
5. Consulter les journaux (`pipeline en pause`, niveau `WARNING`) : `docker compose logs app`.

## Traitement batch

Le job `jobs/orders_batch.py` applique les mêmes règles à un fichier JSONL, sur un cluster Spark (1 master, 2 workers).

```mermaid
flowchart LR
  D[Driver<br/>spark-submit<br/>orders_batch.py + orders_app.zip] -->|soumet| M
  subgraph Cluster[Cluster Spark - docker compose]
    M[Master<br/>:7077, interface :8080]
    M --> W1[Worker 1<br/>1 cœur, 1 Go]
    M --> W2[Worker 2<br/>1 cœur, 1 Go]
  end
```

```bash
docker compose up -d spark-master spark-worker-1 spark-worker-2
mkdir -p build && python -m zipfile -c build/orders_app.zip app
python scripts/gen_batch.py --n 200000
docker compose exec spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --py-files /build/orders_app.zip \
  /jobs/orders_batch.py --input /data/orders.jsonl --job-id tp2
```

Résultat : une ligne `RESULT` et l'application `orders-batch-tp2` dans *Completed Applications* (port 8080). Si un worker s'arrête, ses tâches sont relancées sur l'autre : le `RESULT` est identique.
