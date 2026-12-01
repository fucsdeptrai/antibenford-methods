"""Validate generated AntiBenford CSV files and their ground-truth labels."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

try:
    from src.generate_synthetic import BENFORD_PROBABILITIES, first_digit
except ModuleNotFoundError:  # Support: python src/validate_data.py
    from generate_synthetic import BENFORD_PROBABILITIES, first_digit


def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"{path} has no header")
        return reader.fieldnames, list(reader)


def validate_dataset(
    data_path: Path,
    labels_path: Path,
    metadata_path: Path,
) -> dict[str, Any]:
    data_header, transactions = _read_csv(data_path)
    if data_header != ["source", "target", "amount"]:
        raise ValueError(
            f"{data_path} must have exact header source,target,amount; got {data_header}"
        )

    label_header, label_rows = _read_csv(labels_path)
    required_label_columns = {
        "node_id",
        "is_anomaly",
        "cluster_id",
        "node_type",
        "planted_digit",
    }
    if not required_label_columns.issubset(label_header):
        raise ValueError(f"{labels_path} is missing required label columns")

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    labels: dict[str, dict[str, str]] = {}
    for row in label_rows:
        node = row["node_id"]
        if not node or node in labels:
            raise ValueError(f"empty or duplicate node label in {labels_path}: {node!r}")
        labels[node] = row

    observed_edges: set[tuple[str, str]] = set()
    internal_edges: dict[str, list[dict[str, str]]] = defaultdict(list)
    normal_digit_counts: Counter[int] = Counter()
    all_digit_counts: Counter[int] = Counter()

    for row in transactions:
        source = row["source"]
        target = row["target"]
        if source not in labels or target not in labels:
            raise ValueError(f"transaction references an unlabeled node: {source}, {target}")
        if source == target:
            raise ValueError(f"self-loop found for {source}")
        edge = (source, target)
        if edge in observed_edges:
            raise ValueError(f"duplicate edge found: {edge}")
        observed_edges.add(edge)

        try:
            amount = int(row["amount"])
        except ValueError as exc:
            raise ValueError(f"non-integer amount {row['amount']!r}") from exc
        if amount <= 0 or not math.isfinite(float(amount)):
            raise ValueError(f"invalid amount {amount}")
        digit = first_digit(amount)
        all_digit_counts[digit] += 1

        source_label = labels[source]
        target_label = labels[target]
        same_cluster = source_label["cluster_id"] == target_label["cluster_id"]
        if same_cluster:
            internal_edges[source_label["cluster_id"]].append(row)
        is_planted_internal = (
            same_cluster
            and source_label["is_anomaly"] == "1"
            and source_label["planted_digit"]
        )
        if not is_planted_internal:
            normal_digit_counts[digit] += 1

    if data_path.stem.startswith("synthetic_"):
        _validate_synthetic(
            labels=labels,
            internal_edges=internal_edges,
            normal_digit_counts=normal_digit_counts,
            metadata=metadata,
        )
    elif data_path.stem == "fixed_price_test":
        _validate_fixed_price(
            transactions=transactions,
            labels=labels,
            metadata=metadata,
        )
    elif data_path.stem == "fixed_price_chain_test":
        _validate_fixed_price_chain(
            transactions=transactions,
            labels=labels,
            metadata=metadata,
        )

    return {
        "dataset": data_path.stem,
        "valid": True,
        "node_count": len(labels),
        "transaction_count": len(transactions),
        "first_digit_counts": {
            str(digit): all_digit_counts.get(digit, 0) for digit in range(1, 10)
        },
    }


def _validate_fixed_price(
    transactions: list[dict[str, str]],
    labels: dict[str, dict[str, str]],
    metadata: dict[str, Any],
) -> None:
    if any(row["is_anomaly"] != "0" for row in labels.values()):
        raise ValueError("fixed-price negative test must contain only normal labels")

    config = metadata["config"]
    statistics = metadata["statistics"]
    normal_user_count = int(config["normal_user_count"])
    if not 500 <= normal_user_count <= 1_000:
        raise ValueError("fixed-price background must contain 500-1,000 normal users")

    store_id = str(config["fixed_price_store_id"])
    expected_amount = int(config["fixed_price_amount"])
    expected_fixed_count = int(config["fixed_price_customer_count"])
    store_edges = [row for row in transactions if row["target"] == store_id]
    if len(store_edges) != expected_fixed_count:
        raise ValueError(
            f"expected {expected_fixed_count} fixed-price store edges, "
            f"got {len(store_edges)}"
        )
    if any(int(row["amount"]) != expected_amount for row in store_edges):
        raise ValueError("pho-shop transactions must all use the configured fixed price")
    if len({row["source"] for row in store_edges}) != expected_fixed_count:
        raise ValueError("fixed-price customers must be distinct normal users")

    background_edges = [row for row in transactions if row["target"] != store_id]
    _validate_benford_background(background_edges)
    if len(labels) != int(statistics["node_count"]):
        raise ValueError("fixed-price metadata node count does not match labels")


def _validate_fixed_price_chain(
    transactions: list[dict[str, str]],
    labels: dict[str, dict[str, str]],
    metadata: dict[str, Any],
) -> None:
    if any(row["is_anomaly"] != "0" for row in labels.values()):
        raise ValueError("fixed-price chain test must contain only normal labels")

    config = metadata["config"]
    statistics = metadata["statistics"]
    normal_user_count = int(config["normal_user_count"])
    if not 500 <= normal_user_count <= 1_000:
        raise ValueError("fixed-price background must contain 500-1,000 normal users")

    chain_store_ids = {str(node) for node in config["chain_store_ids"]}
    chain_store_count = int(config["chain_store_count"])
    if not 15 <= chain_store_count <= 20:
        raise ValueError("fixed-price chain must contain 15-20 stores")
    if len(chain_store_ids) != chain_store_count:
        raise ValueError("fixed-price chain store IDs are inconsistent")

    expected_amount = int(config["fixed_price_amount"])
    chain_edges = [
        row
        for row in transactions
        if row["source"] in chain_store_ids and row["target"] in chain_store_ids
    ]
    expected_chain_count = chain_store_count * (chain_store_count - 1)
    if len(chain_edges) != expected_chain_count:
        raise ValueError(
            f"expected {expected_chain_count} fixed-price chain edges, "
            f"got {len(chain_edges)}"
        )
    if any(int(row["amount"]) != expected_amount for row in chain_edges):
        raise ValueError("chain-store transactions must use the configured fixed price")

    background_edges = [
        row
        for row in transactions
        if row["source"] not in chain_store_ids and row["target"] not in chain_store_ids
    ]
    _validate_benford_background(background_edges)
    if len(labels) != int(statistics["node_count"]):
        raise ValueError("fixed-price chain metadata node count does not match labels")


def _validate_benford_background(
    background_edges: list[dict[str, str]],
) -> None:
    background_digit_counts = Counter(
        first_digit(int(row["amount"])) for row in background_edges
    )
    background_total = len(background_edges)
    if background_total == 0:
        raise ValueError("fixed-price scenario has no Benford background edges")
    max_absolute_error = max(
        abs(
            background_digit_counts[digit] / background_total
            - BENFORD_PROBABILITIES[digit - 1]
        )
        for digit in range(1, 10)
    )
    if max_absolute_error > 0.03:
        raise ValueError(
            "fixed-price background is unexpectedly far from Benford: "
            f"max absolute error={max_absolute_error:.4f}"
        )


def _validate_synthetic(
    labels: dict[str, dict[str, str]],
    internal_edges: dict[str, list[dict[str, str]]],
    normal_digit_counts: Counter[int],
    metadata: dict[str, Any],
) -> None:
    cluster_ids = {row["cluster_id"] for row in labels.values()}
    if len(cluster_ids) != 9:
        raise ValueError(f"paper setup requires 9 total clusters, got {len(cluster_ids)}")

    anomaly_cluster_ids = {
        row["cluster_id"] for row in labels.values() if row["is_anomaly"] == "1"
    }
    if len(anomaly_cluster_ids) != 3:
        raise ValueError("paper setup requires exactly 3 anomaly clusters")

    for cluster_id in cluster_ids:
        cluster_labels = [row for row in labels.values() if row["cluster_id"] == cluster_id]
        users = sum(row["node_type"] == "user" for row in cluster_labels)
        objects = sum(row["node_type"] == "object" for row in cluster_labels)
        expected_internal_edges = users * objects
        if len(internal_edges[cluster_id]) != expected_internal_edges:
            raise ValueError(
                f"cluster {cluster_id} is not a complete biclique: "
                f"expected {expected_internal_edges} internal edges, "
                f"got {len(internal_edges[cluster_id])}"
            )

        planted_digits = {
            row["planted_digit"] for row in cluster_labels if row["planted_digit"]
        }
        if planted_digits:
            if len(planted_digits) != 1:
                raise ValueError(f"cluster {cluster_id} has inconsistent planted digits")
            planted_digit = int(next(iter(planted_digits)))
            if any(
                first_digit(int(row["amount"])) != planted_digit
                for row in internal_edges[cluster_id]
            ):
                raise ValueError(f"cluster {cluster_id} violates its planted digit")

    normal_total = sum(normal_digit_counts.values())
    if normal_total == 0:
        raise ValueError("no Benford-sampled edges found")
    max_absolute_error = max(
        abs(normal_digit_counts[digit] / normal_total - BENFORD_PROBABILITIES[digit - 1])
        for digit in range(1, 10)
    )
    if max_absolute_error > 0.03:
        raise ValueError(
            "normal-edge first-digit distribution is unexpectedly far from Benford: "
            f"max absolute error={max_absolute_error:.4f}"
        )

    expected_stats = metadata["statistics"]
    if len(labels) != int(expected_stats["node_count"]):
        raise ValueError("metadata node count does not match labels")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--labels-dir", type=Path, default=Path("labels"))
    parser.add_argument("--metadata-dir", type=Path, default=Path("metadata"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    results: list[dict[str, Any]] = []
    for data_path in sorted(args.data_dir.glob("*.csv")):
        if data_path.stem == "fixed_price_test":
            labels_path = args.labels_dir / "fixed_price_labels.csv"
        elif data_path.stem == "fixed_price_chain_test":
            labels_path = args.labels_dir / "fixed_price_chain_labels.csv"
        else:
            labels_path = args.labels_dir / f"{data_path.stem}_labels.csv"
        metadata_path = args.metadata_dir / f"{data_path.stem}.json"
        results.append(validate_dataset(data_path, labels_path, metadata_path))
    if not results:
        raise SystemExit(f"no CSV files found in {args.data_dir}")
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

