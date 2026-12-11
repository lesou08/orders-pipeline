"""Règles métier des commandes.

Ce module ne lit ni n'écrit rien (pas de réseau, pas de fichier) :
il se teste unitairement, et il est partagé par l'API et par le job Spark.
"""
from __future__ import annotations

from dataclasses import dataclass

SUPPORTED_CURRENCIES = {"EUR", "USD", "XOF"}


class InvalidOrder(ValueError):
    """Commande rejetée par les règles de qualité."""


@dataclass(frozen=True)
class CleanOrder:
    order_id: str
    customer_id: str
    currency: str
    total: float
    items_count: int


def compute_total(items: list[dict]) -> float:
    """Somme des lignes (qty * unit_price), arrondie à 2 décimales."""
    return round(sum(item["qty"] * item["unit_price"] for item in items), 2)


def clean_order(raw: dict) -> CleanOrder:
    """Valide et normalise une commande brute.

    Lève InvalidOrder si la commande enfreint l'une des trois règles qualité.
    """
    items = raw.get("items") or []

    # Règle 1 : une commande contient au moins une ligne.
    if not items:
        raise InvalidOrder("commande sans ligne")

    # Règle 2 : chaque ligne a une quantité positive et un prix positif ou nul.
    if any(item["qty"] <= 0 or item["unit_price"] < 0 for item in items):
        raise InvalidOrder("quantité ou prix invalide")

    # Règle 3 : la devise fait partie des devises acceptées.
    currency = raw.get("currency", "EUR").upper()
    if currency not in SUPPORTED_CURRENCIES:
        raise InvalidOrder(f"devise non supportée : {currency}")

    return CleanOrder(
        order_id=raw["order_id"].strip(),
        customer_id=raw["customer_id"].strip(),
        currency=currency,
        total=compute_total(items),
        items_count=len(items),
    )
