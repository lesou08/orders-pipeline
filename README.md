# orders-pipeline

**Auteur : Souleyman ADOUM HASSAN** - M2 EID, EPSI - DOCE945

## 1. Objectif et responsable

Ce pipeline ingère des commandes, les valide et les nettoie avec les mêmes règles qualité, en temps réel (API FastAPI) et en batch (job Spark).
Responsable : le binôme du dépôt (`lesou08`) ; ouvrir une *issue* GitHub en cas de problème.

## 2. Sources, destinations, fréquence

- **Sources** : commandes JSON envoyées sur `POST /orders` ; fichier JSONL d'historique pour le batch.
- **Destinations** : stockage en mémoire de l'API (`GET /orders/{order_id}`) ; bilan `RESULT` du job Spark.
- **Fréquence** : temps réel pour l'API, à la demande pour le batch.

## 3. Contrat de données et règles qualité

Une commande contient `order_id`, `customer_id`, `currency` (`EUR` par défaut) et au moins une ligne `items` (`sku`, `qty`, `unit_price`).
Elle est rejetée (code `422`) si elle n'a aucune ligne, si une quantité est nulle ou un prix négatif, ou si la devise n'est pas `EUR`, `USD` ou `XOF`.
Détail : [docs/index.md](docs/index.md).

## 4. Lancer, tester, déployer

```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --reload          # API, Swagger sur /docs
pytest -q && ruff check .              # tests et linter
mkdocs serve -a 0.0.0.0:8001           # portail de documentation
```

## 5. Exploitation

- Santé : `curl -fs localhost:8000/health` doit renvoyer `"status": "ok"`.
- Réponse `503` : pipeline en pause, relancer avec `POST /admin/pause/false`.

Procédures détaillées : [docs/architecture.md](docs/architecture.md).
