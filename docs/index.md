# orders-pipeline

Ingestion et nettoyage de commandes : une API temps réel (`app/main.py`) et un job Spark batch (`jobs/orders_batch.py`) appliquent les mêmes règles qualité (`app/transform.py`).

## Contrat de données

Source : classes `OrderIn` et `Item` dans `app/main.py`.

**Commande (`OrderIn`)**

| Champ         | Type         | Obligatoire | Défaut  | Exemple      |
|---------------|--------------|-------------|---------|--------------|
| `order_id`    | `str`        | oui         | –       | `"ORD-1001"` |
| `customer_id` | `str`        | oui         | –       | `"CUST-42"`  |
| `currency`    | `str`        | non         | `"EUR"` | `"EUR"`      |
| `items`       | `list[Item]` | oui         | –       | voir ci-dessous |

**Ligne de commande (`Item`)**

| Champ        | Type    | Obligatoire | Exemple     |
|--------------|---------|-------------|-------------|
| `sku`        | `str`   | oui         | `"SKU-001"` |
| `qty`        | `int`   | oui         | `2`         |
| `unit_price` | `float` | oui         | `19.9`      |

L'en-tête HTTP optionnel `X-Job-Id` sert à corréler les journaux ; s'il est absent, l'API génère un identifiant.

## Exemple de requête

```bash
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"order_id": "ORD-1001", "customer_id": "CUST-42", "currency": "EUR", "items": [{"sku": "SKU-001", "qty": 2, "unit_price": 19.9}]}'
```

Réponse `201` : la commande nettoyée (`order_id`, `customer_id`, `currency`, `total`, `items_count`) et son `job_id`.
Relecture : `curl http://localhost:8000/orders/ORD-1001`.

## Réponses

Source : fonction `ingest()` dans `app/main.py`.

| Code  | Signification     | Cas                                                                       |
|-------|-------------------|---------------------------------------------------------------------------|
| `201` | Commande ingérée  | Format correct et règles qualité respectées : commande stockée            |
| `422` | Commande rejetée  | Format invalide, ou règle qualité enfreinte ; le motif est dans `detail`  |
| `503` | Pipeline en pause | `POST /admin/pause/true` a été appelé ; `detail` vaut `pipeline en pause` |

`GET /orders/{order_id}` renvoie `404` (`commande inconnue`) si la commande n'a pas été stockée.

## Règles de rejet

Source : fonction `clean_order()` dans `app/transform.py`. Les mêmes règles s'appliquent dans l'API et dans le job Spark.

| Règle | Condition de rejet                                         | Motif renvoyé                     |
|-------|------------------------------------------------------------|-----------------------------------|
| 1     | Aucune ligne (`items` vide ou absent)                      | `commande sans ligne`             |
| 2     | Une ligne a `qty <= 0` ou `unit_price < 0`                 | `quantité ou prix invalide`       |
| 3     | Devise hors `EUR`, `USD`, `XOF` (après mise en majuscules) | `devise non supportée : <DEVISE>` |

Les règles sont vérifiées dans cet ordre : seule la première règle enfreinte est renvoyée.
Une commande acceptée est normalisée : identifiants sans espaces autour, devise en majuscules, total = somme de `qty × unit_price` arrondie à 2 décimales.
