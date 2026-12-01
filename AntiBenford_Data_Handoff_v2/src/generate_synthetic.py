"""Generate the synthetic AntiBenford datasets described in Section 4.2.

The generated transaction CSVs intentionally contain only the shared contract
columns: source, target, amount. Ground-truth labels and metadata are written to
separate files so detection methods cannot accidentally consume the labels.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


BENFORD_PROBABILITIES = tuple(math.log10(1 + 1 / digit) for digit in range(1, 10))


@dataclass(frozen=True)
class SyntheticConfig:
    """Configuration for one synthetic experiment.

    The paper uses nine clusters in total: six normal clusters and three
    planted anomalous clusters. Cluster size means total nodes in the biclique,
    split as evenly as possible between user and object nodes.
    """

    anomaly_size: int
    seed: int = 42
    normal_cluster_size: int = 80
    normal_cluster_count: int = 6
    anomaly_digits: tuple[int, int, int] = (1, 2, 3)
    inter_cluster_probability: float = 0.1
    max_amount_magnitude: int = 5

    def validate(self) -> None:
        if self.anomaly_size < 2:
            raise ValueError("anomaly_size must be at least 2")
        if self.normal_cluster_size < 2:
            raise ValueError("normal_cluster_size must be at least 2")
        if self.normal_cluster_count < 1:
            raise ValueError("normal_cluster_count must be positive")
        if len(self.anomaly_digits) != 3:
            raise ValueError("the paper setup requires exactly three anomaly digits")
        if any(digit not in range(1, 10) for digit in self.anomaly_digits):
            raise ValueError("anomaly digits must be in 1..9")
        if not 0.0 <= self.inter_cluster_probability <= 1.0:
            raise ValueError("inter_cluster_probability must be between 0 and 1")
        if self.max_amount_magnitude < 0:
            raise ValueError("max_amount_magnitude must be non-negative")


@dataclass(frozen=True)
class Cluster:
    cluster_id: int
    users: tuple[str, ...]
    objects: tuple[str, ...]
    is_anomaly: bool
    planted_digit: int | None

    @property
    def nodes(self) -> tuple[str, ...]:
        return self.users + self.objects


def first_digit(amount: int | float) -> int:
    """Return the first significant decimal digit of a positive amount."""

    value = abs(float(amount))
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"amount must be finite and positive, got {amount!r}")
    exponent = math.floor(math.log10(value))
    digit = int(value / (10**exponent))
    return min(digit, 9)


def _balanced_partition(total_nodes: int) -> tuple[int, int]:
    left = total_nodes // 2
    return left, total_nodes - left


def _make_cluster(
    cluster_id: int,
    total_nodes: int,
    is_anomaly: bool,
    planted_digit: int | None,
) -> Cluster:
    user_count, object_count = _balanced_partition(total_nodes)
    users = tuple(f"u_c{cluster_id}_{index:03d}" for index in range(user_count))
    objects = tuple(f"o_c{cluster_id}_{index:03d}" for index in range(object_count))
    return Cluster(cluster_id, users, objects, is_anomaly, planted_digit)


def _sample_benford_digit(rng: random.Random) -> int:
    draw = rng.random()
    cumulative = 0.0
    for digit, probability in enumerate(BENFORD_PROBABILITIES, start=1):
        cumulative += probability
        if draw <= cumulative:
            return digit
    return 9


def _amount_with_first_digit(
    digit: int,
    rng: random.Random,
    max_magnitude: int,
) -> int:
    """Create a positive integer whose leading digit is exactly ``digit``."""

    magnitude = rng.randint(0, max_magnitude)
    place_value = 10**magnitude
    tail = rng.randrange(place_value) if place_value > 1 else 0
    return digit * place_value + tail


def generate_dataset(
    config: SyntheticConfig,
) -> tuple[list[dict[str, object]], list[dict[str, object]], dict[str, object]]:
    """Generate transaction rows, node labels, and experiment metadata."""

    config.validate()
    topology_rng = random.Random(config.seed)
    digit_rng = random.Random(config.seed + 1)
    amount_rng = random.Random(config.seed + 2)

    clusters: list[Cluster] = []
    for cluster_id in range(config.normal_cluster_count):
        clusters.append(
            _make_cluster(
                cluster_id=cluster_id,
                total_nodes=config.normal_cluster_size,
                is_anomaly=False,
                planted_digit=None,
            )
        )

    for offset, planted_digit in enumerate(config.anomaly_digits):
        cluster_id = config.normal_cluster_count + offset
        clusters.append(
            _make_cluster(
                cluster_id=cluster_id,
                total_nodes=config.anomaly_size,
                is_anomaly=True,
                planted_digit=planted_digit,
            )
        )

    transactions: list[dict[str, object]] = []
    digit_histogram: Counter[int] = Counter()
    internal_edge_count = 0
    cross_edge_count = 0

    for source_cluster in clusters:
        for target_cluster in clusters:
            same_cluster = source_cluster.cluster_id == target_cluster.cluster_id
            for source in source_cluster.users:
                for target in target_cluster.objects:
                    if not same_cluster and topology_rng.random() >= config.inter_cluster_probability:
                        continue

                    if same_cluster and source_cluster.is_anomaly:
                        assert source_cluster.planted_digit is not None
                        digit = source_cluster.planted_digit
                    else:
                        digit = _sample_benford_digit(digit_rng)

                    amount = _amount_with_first_digit(
                        digit,
                        amount_rng,
                        config.max_amount_magnitude,
                    )
                    transactions.append(
                        {"source": source, "target": target, "amount": amount}
                    )
                    digit_histogram[digit] += 1
                    if same_cluster:
                        internal_edge_count += 1
                    else:
                        cross_edge_count += 1

    labels: list[dict[str, object]] = []
    for cluster in clusters:
        for node in cluster.users:
            labels.append(
                {
                    "node_id": node,
                    "is_anomaly": int(cluster.is_anomaly),
                    "cluster_id": cluster.cluster_id,
                    "node_type": "user",
                    "planted_digit": cluster.planted_digit or "",
                }
            )
        for node in cluster.objects:
            labels.append(
                {
                    "node_id": node,
                    "is_anomaly": int(cluster.is_anomaly),
                    "cluster_id": cluster.cluster_id,
                    "node_type": "object",
                    "planted_digit": cluster.planted_digit or "",
                }
            )

    metadata: dict[str, object] = {
        "config": {
            **asdict(config),
            "anomaly_digits": list(config.anomaly_digits),
        },
        "paper_setup": {
            "total_cluster_count": len(clusters),
            "normal_cluster_count": config.normal_cluster_count,
            "anomaly_cluster_count": len(config.anomaly_digits),
            "cluster_type": "balanced_bipartite_clique",
        },
        "statistics": {
            "node_count": len(labels),
            "anomaly_node_count": sum(int(row["is_anomaly"]) for row in labels),
            "transaction_count": len(transactions),
            "internal_edge_count": internal_edge_count,
            "cross_edge_count": cross_edge_count,
            "first_digit_counts": {
                str(digit): digit_histogram.get(digit, 0) for digit in range(1, 10)
            },
        },
    }
    return transactions, labels, metadata


def _write_csv(path: Path, rows: Iterable[dict[str, object]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_dataset(
    config: SyntheticConfig,
    data_path: Path,
    labels_path: Path,
    metadata_path: Path,
) -> dict[str, object]:
    transactions, labels, metadata = generate_dataset(config)
    _write_csv(data_path, transactions, ["source", "target", "amount"])
    _write_csv(
        labels_path,
        labels,
        ["node_id", "is_anomaly", "cluster_id", "node_type", "planted_digit"],
    )
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return metadata


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=[20, 50, 80, 110],
        help="Total node counts for each planted anomalous biclique.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Base random seed.")
    parser.add_argument("--output-dir", type=Path, default=Path("data"))
    parser.add_argument("--labels-dir", type=Path, default=Path("labels"))
    parser.add_argument("--metadata-dir", type=Path, default=Path("metadata"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summaries: list[dict[str, object]] = []
    for anomaly_size in args.sizes:
        config = SyntheticConfig(
            anomaly_size=anomaly_size,
            seed=args.seed + anomaly_size,
        )
        stem = f"synthetic_size{anomaly_size}"
        metadata = write_dataset(
            config=config,
            data_path=args.output_dir / f"{stem}.csv",
            labels_path=args.labels_dir / f"{stem}_labels.csv",
            metadata_path=args.metadata_dir / f"{stem}.json",
        )
        summaries.append(
            {
                "dataset": stem,
                **metadata["statistics"],  # type: ignore[arg-type]
            }
        )
    print(json.dumps(summaries, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

