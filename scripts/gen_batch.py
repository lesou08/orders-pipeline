"""Génère un fichier de commandes au format JSONL, dont une part d'invalides.

La moitié des invalides n'a aucune ligne, l'autre moitié est en devise GBP (non supportée).

Usage :
    python scripts/gen_batch.py --n 200000
"""
import argparse
import json
import random


def make_order(i: int, bad_ratio: float) -> dict:
    """Construit la commande numéro i ; une part bad_ratio des commandes est invalide."""
    draw = random.random()
    line = {
        "sku": f"SKU-{random.randint(1, 50)}",
        "qty": random.randint(1, 5),
        "unit_price": round(random.uniform(1, 100), 2),
    }

    items = [line]
    currency = "EUR"
    if draw < bad_ratio / 2:
        items = []
    elif draw < bad_ratio:
        currency = "GBP"

    return {
        "order_id": f"ORD-{i}",
        "customer_id": f"C-{random.randint(1, 500)}",
        "currency": currency,
        "items": items,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=100000, help="nombre de commandes")
    parser.add_argument("--bad", type=float, default=0.1, help="part de commandes invalides")
    parser.add_argument("--out", default="data/orders.jsonl", help="fichier produit")
    args = parser.parse_args()

    random.seed(42)  # même fichier à chaque exécution
    with open(args.out, "w", encoding="utf-8") as f:
        for i in range(args.n):
            f.write(json.dumps(make_order(i, args.bad)) + "\n")

    print(f"{args.n} commandes écrites dans {args.out}")


if __name__ == "__main__":
    main()
