"""Generate a benign fixed-price scenario embedded in a Benford background."""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

try:
    from src.generate_synthetic import BENFORD_PROBABILITIES
except ModuleNotFoundError:  # Support: python src/generate_fixed_price.py
    from generate_synthetic import BENFORD_PROBABILITIES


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
    max_magnitude: int = 5,
) -> int:
    magnitude = rng.randint(0, max_magnitude)
    place_value = 10**magnitude
    tail = rng.randrange(place_value) if place_value > 1 else 0
    return digit * place_value + tail


def _validate_background_config(
    normal_user_count: int,
    normal_merchant_count: int,
    transactions_per_user: int,
) -> None:
    if not 500 <= normal_user_count <= 1_000:
        raise ValueError("normal_user_count must be between 500 and 1,000")
    if normal_merchant_count < 1:
        raise ValueError("normal_merchant_count must be positive")
    if not 1 <= transactions_per_user <= normal_merchant_count:
        raise ValueError(
            "transactions_per_user must be between 1 and normal_merchant_count"
        )


def _generate_benford_background(
    normal_user_count: int,
    normal_merchant_count: int,
    transactions_per_user: int,
    seed: int,
) -> tuple[list[dict[str, object]], list[str], list[str], random.Random]:
    _validate_background_config(
        normal_user_count,
        normal_merchant_count,
        transactions_per_user,
    )
    topology_rng = random.Random(seed)
    digit_rng = random.Random(seed + 1)
    amount_rng = random.Random(seed + 2)
    users = [f"normal_user_{index:04d}" for index in range(normal_user_count)]
    merchants = [
        f"normal_merchant_{index:03d}" for index in range(normal_merchant_count)
    ]
    transactions: list[dict[str, object]] = []
    for user in users:
        selected_merchants = topology_rng.sample(merchants, transactions_per_user)
        for merchant in selected_merchants:
            digit = _sample_benford_digit(digit_rng)
            transactions.append(
                {
                    "source": user,
                    "target": merchant,
                    "amount": _amount_with_first_digit(digit, amount_rng),
                }
            )
    return transactions, users, merchants, topology_rng


def generate_fixed_price_dataset(
    normal_user_count: int = 700,
    normal_merchant_count: int = 100,
    transactions_per_user: int = 8,
    fixed_price_customer_count: int = 250,
    amount: int = 50_000,
    seed: int = 142,
) -> tuple[list[dict[str, object]], list[dict[str, object]], dict[str, object]]:
    if not 1 <= fixed_price_customer_count <= normal_user_count:
        raise ValueError(
            "fixed_price_customer_count must be between 1 and normal_user_count"
        )
    if amount <= 0:
        raise ValueError("amount must be positive")

    transactions, users, merchants, topology_rng = _generate_benford_background(
        normal_user_count,
        normal_merchant_count,
        transactions_per_user,
        seed,
    )
    fixed_price_store = "pho_shop_50k"

    fixed_price_customers = topology_rng.sample(users, fixed_price_customer_count)
    transactions.extend(
        {
            "source": customer,
            "target": fixed_price_store,
            "amount": amount,
        }
        for customer in fixed_price_customers
    )

    labels = [
        {
            "node_id": node,
            "is_anomaly": 0,
            "cluster_id": cluster_id,
            "node_type": node_type,
            "planted_digit": "",
        }
        for node_type, cluster_id, nodes in (
            ("user", "background", users),
            ("merchant", "background", merchants),
            ("merchant", "pho_50k", [fixed_price_store]),
        )
        for node in nodes
    ]
    metadata: dict[str, object] = {
        "scenario": "benign_fixed_price_store_on_benford_background",
        "description": (
            "A legitimate 50,000 VND pho shop receives payments from normal users "
            "inside a larger Benford-distributed transaction network. All nodes are "
            "ground-truth negatives."
        ),
        "config": {
            "seed": seed,
            "normal_user_count": normal_user_count,
            "normal_merchant_count": normal_merchant_count,
            "transactions_per_user": transactions_per_user,
            "fixed_price_customer_count": fixed_price_customer_count,
            "fixed_price_amount": amount,
            "fixed_price_store_id": fixed_price_store,
        },
        "statistics": {
            "node_count": len(labels),
            "transaction_count": len(transactions),
            "background_transaction_count": normal_user_count
            * transactions_per_user,
            "fixed_price_transaction_count": fixed_price_customer_count,
            "amount": amount,
            "first_digit": int(str(amount)[0]),
            "positive_ground_truth_count": 0,
        },
    }
    return transactions, labels, metadata


def generate_fixed_price_chain_dataset(
    normal_user_count: int = 700,
    normal_merchant_count: int = 100,
    transactions_per_user: int = 8,
    chain_store_count: int = 20,
    amount: int = 500_000,
    seed: int = 242,
) -> tuple[list[dict[str, object]], list[dict[str, object]], dict[str, object]]:
    if not 15 <= chain_store_count <= 20:
        raise ValueError("chain_store_count must be between 15 and 20")
    if amount <= 0:
        raise ValueError("amount must be positive")

    transactions, users, merchants, _ = _generate_benford_background(
        normal_user_count,
        normal_merchant_count,
        transactions_per_user,
        seed,
    )
    chain_stores = [f"chain_store_{index:02d}" for index in range(chain_store_count)]
    transactions.extend(
        {"source": source, "target": target, "amount": amount}
        for source in chain_stores
        for target in chain_stores
        if source != target
    )
    labels = [
        {
            "node_id": node,
            "is_anomaly": 0,
            "cluster_id": cluster_id,
            "node_type": node_type,
            "planted_digit": "",
        }
        for node_type, cluster_id, nodes in (
            ("user", "background", users),
            ("merchant", "background", merchants),
            ("merchant", "fixed_price_chain", chain_stores),
        )
        for node in nodes
    ]
    chain_transaction_count = chain_store_count * (chain_store_count - 1)
    metadata: dict[str, object] = {
        "scenario": "benign_fixed_price_chain_on_benford_background",
        "description": (
            "A legitimate chain of stores transfers a fixed 500,000 VND amount "
            "between every pair of stores inside a Benford background. All nodes "
            "are ground-truth negatives."
        ),
        "config": {
            "seed": seed,
            "normal_user_count": normal_user_count,
            "normal_merchant_count": normal_merchant_count,
            "transactions_per_user": transactions_per_user,
            "chain_store_count": chain_store_count,
            "fixed_price_amount": amount,
            "chain_store_ids": chain_stores,
        },
        "statistics": {
            "node_count": len(labels),
            "transaction_count": len(transactions),
            "background_transaction_count": normal_user_count
            * transactions_per_user,
            "fixed_price_transaction_count": chain_transaction_count,
            "amount": amount,
            "first_digit": int(str(amount)[0]),
            "positive_ground_truth_count": 0,
        },
    }
    return transactions, labels, metadata


def _write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_fixed_price_dataset(
    data_path: Path,
    labels_path: Path,
    metadata_path: Path,
    normal_user_count: int = 700,
    normal_merchant_count: int = 100,
    transactions_per_user: int = 8,
    fixed_price_customer_count: int = 250,
    amount: int = 50_000,
    seed: int = 142,
) -> dict[str, object]:
    transactions, labels, metadata = generate_fixed_price_dataset(
        normal_user_count=normal_user_count,
        normal_merchant_count=normal_merchant_count,
        transactions_per_user=transactions_per_user,
        fixed_price_customer_count=fixed_price_customer_count,
        amount=amount,
        seed=seed,
    )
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


def write_fixed_price_chain_dataset(
    data_path: Path,
    labels_path: Path,
    metadata_path: Path,
    normal_user_count: int = 700,
    normal_merchant_count: int = 100,
    transactions_per_user: int = 8,
    chain_store_count: int = 20,
    amount: int = 500_000,
    seed: int = 242,
) -> dict[str, object]:
    transactions, labels, metadata = generate_fixed_price_chain_dataset(
        normal_user_count=normal_user_count,
        normal_merchant_count=normal_merchant_count,
        transactions_per_user=transactions_per_user,
        chain_store_count=chain_store_count,
        amount=amount,
        seed=seed,
    )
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
    parser.add_argument("--normal-users", type=int, default=700)
    parser.add_argument("--normal-merchants", type=int, default=100)
    parser.add_argument("--transactions-per-user", type=int, default=8)
    parser.add_argument("--fixed-price-customers", type=int, default=250)
    parser.add_argument("--amount", type=int, default=50_000)
    parser.add_argument("--seed", type=int, default=142)
    parser.add_argument("--output", type=Path, default=Path("data/fixed_price_test.csv"))
    parser.add_argument(
        "--labels",
        type=Path,
        default=Path("labels/fixed_price_labels.csv"),
    )
    parser.add_argument(
        "--metadata",
        type=Path,
        default=Path("metadata/fixed_price_test.json"),
    )
    parser.add_argument("--chain-stores", type=int, default=20)
    parser.add_argument("--chain-amount", type=int, default=500_000)
    parser.add_argument("--chain-seed", type=int, default=242)
    parser.add_argument(
        "--chain-output",
        type=Path,
        default=Path("data/fixed_price_chain_test.csv"),
    )
    parser.add_argument(
        "--chain-labels",
        type=Path,
        default=Path("labels/fixed_price_chain_labels.csv"),
    )
    parser.add_argument(
        "--chain-metadata",
        type=Path,
        default=Path("metadata/fixed_price_chain_test.json"),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pho_metadata = write_fixed_price_dataset(
        data_path=args.output,
        labels_path=args.labels,
        metadata_path=args.metadata,
        normal_user_count=args.normal_users,
        normal_merchant_count=args.normal_merchants,
        transactions_per_user=args.transactions_per_user,
        fixed_price_customer_count=args.fixed_price_customers,
        amount=args.amount,
        seed=args.seed,
    )
    chain_metadata = write_fixed_price_chain_dataset(
        data_path=args.chain_output,
        labels_path=args.chain_labels,
        metadata_path=args.chain_metadata,
        normal_user_count=args.normal_users,
        normal_merchant_count=args.normal_merchants,
        transactions_per_user=args.transactions_per_user,
        chain_store_count=args.chain_stores,
        amount=args.chain_amount,
        seed=args.chain_seed,
    )
    print(
        json.dumps(
            {"pho_shop": pho_metadata, "fixed_price_chain": chain_metadata},
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()

