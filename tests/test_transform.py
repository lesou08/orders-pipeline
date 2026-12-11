"""Tests unitaires des règles métier (app/transform.py)."""
from app.transform import clean_order


def test_cas_nominal():
    commande = {
        "order_id": "A1",
        "customer_id": "C1",
        "currency": "EUR",
        "items": [{"sku": "S", "qty": 2, "unit_price": 5.0}],
    }

    assert clean_order(commande).total == 10.0


# TP2-A : écrivez deux tests sur le même modèle.
#
#   test_devise_inconnue_rejetee   devise "GBP"
#   test_quantite_nulle_rejetee    "qty": 0
#
# Pour vérifier qu'une commande est rejetée, ajoutez en haut du fichier :
#
#   import pytest
#   from app.transform import InvalidOrder
#
# puis écrivez :
#
#   with pytest.raises(InvalidOrder):
#       clean_order(commande)
