"""Job Spark batch : applique aux commandes d'un fichier les mêmes règles que l'API.

Les règles métier (app/transform.py) sont envoyées aux workers dans l'archive
orders_app.zip, grâce à l'option --py-files de spark-submit.

Usage :
    spark-submit --py-files orders_app.zip jobs/orders_batch.py --input data/orders.jsonl
"""
from __future__ import annotations

import argparse
import json

from pyspark.sql import SparkSession


def process(line: str) -> tuple[str, str, float]:
    """Juge une commande (une ligne JSON) : renvoie (statut, devise ou motif, montant)."""
    # Import fait ici : ce code s'exécute sur les workers, qui lisent orders_app.zip.
    from app.transform import InvalidOrder, clean_order

    try:
        order = clean_order(json.loads(line))
    except InvalidOrder as exc:
        motif = str(exc).split(":")[0].strip()
        return ("rejected", motif, 0.0)
    except (ValueError, KeyError, TypeError):
        return ("rejected", "ligne illisible", 0.0)

    return ("valid", order.currency, order.total)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="fichier JSONL de commandes")
    parser.add_argument("--job-id", default="job-batch", help="identifiant de l'exécution")
    args = parser.parse_args()

    spark = SparkSession.builder.appName(f"orders-batch-{args.job_id}").getOrCreate()

    # 1. Le driver lit le fichier, puis répartit les lignes en 8 partitions.
    #    En production, les workers liraient directement un stockage partagé (S3, HDFS).
    with open(args.input, encoding="utf-8") as f:
        lines = f.read().splitlines()
    results = spark.sparkContext.parallelize(lines, 8).map(process).cache()

    # 2. Les workers jugent chaque commande ; on compte les valides et les rejets par motif.
    valid = results.filter(lambda r: r[0] == "valid")
    rejected = (
        results.filter(lambda r: r[0] == "rejected")
        .map(lambda r: (r[1], 1))
        .reduceByKey(lambda a, b: a + b)
        .collectAsMap()
    )
    amount_eur = valid.filter(lambda r: r[1] == "EUR").map(lambda r: r[2]).sum()

    # 3. Le driver affiche le bilan sur une ligne, facile à retrouver dans les journaux.
    summary = {
        "job_id": args.job_id,
        "total": results.count(),
        "valid": valid.count(),
        "rejected": rejected,
        "amount_eur": round(amount_eur, 2),
    }
    print("RESULT " + json.dumps(summary, ensure_ascii=False))

    spark.stop()


if __name__ == "__main__":
    main()
