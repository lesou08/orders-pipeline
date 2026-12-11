"""Test d'intégration : une commande envoyée à l'API peut être relue."""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_flux_complet_post_puis_get():
    commande = {
        "order_id": "ORD-1",
        "customer_id": "C-1",
        "items": [{"sku": "S", "qty": 2, "unit_price": 10.0}],
    }

    reponse = client.post("/orders", json=commande)
    assert reponse.status_code == 201

    relue = client.get("/orders/ORD-1")
    assert relue.status_code == 200
    assert relue.json()["total"] == 20.0
