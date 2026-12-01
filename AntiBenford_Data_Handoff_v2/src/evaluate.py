"""Evaluate detected node sets against AntiBenford ground truth labels."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


def _read_labels(path: Path) -> tuple[dict[str, bool], dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"node_id", "is_anomaly"}
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise ValueError(f"labels CSV must contain columns {sorted(required)}")
        labels: dict[str, bool] = {}
        clusters: dict[str, str] = {}
        for row in reader:
            node_id = row["node_id"].strip()
            if not node_id:
                raise ValueError("labels CSV contains an empty node_id")
            if node_id in labels:
                raise ValueError(f"duplicate label for node_id {node_id!r}")
            raw_label = row["is_anomaly"].strip().lower()
            if raw_label not in {"0", "1", "false", "true"}:
                raise ValueError(f"invalid is_anomaly value {row['is_anomaly']!r}")
            labels[node_id] = raw_label in {"1", "true"}
            clusters[node_id] = row.get("cluster_id", "").strip()
    return labels, clusters


def _read_predictions(path: Path) -> tuple[set[str], int]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or "node_id" not in reader.fieldnames:
            raise ValueError("predictions CSV must contain a node_id column")
        nodes: list[str] = []
        for row in reader:
            node_id = row["node_id"].strip()
            if node_id:
                nodes.append(node_id)
    unique_nodes = set(nodes)
    return unique_nodes, len(nodes) - len(unique_nodes)


def _safe_divide(numerator: int | float, denominator: int | float) -> float:
    return float(numerator / denominator) if denominator else 0.0


def evaluate_sets(
    labels: dict[str, bool],
    clusters: dict[str, str],
    predicted_nodes: set[str],
    runtime_sec: float | None = None,
    duplicate_predictions_removed: int = 0,
) -> dict[str, Any]:
    positive_nodes = {node for node, is_anomaly in labels.items() if is_anomaly}
    negative_nodes = set(labels) - positive_nodes

    true_positive_nodes = predicted_nodes & positive_nodes
    false_positive_nodes = predicted_nodes - positive_nodes
    false_negative_nodes = positive_nodes - predicted_nodes
    unknown_nodes = predicted_nodes - set(labels)

    tp = len(true_positive_nodes)
    fp = len(false_positive_nodes)
    fn = len(false_negative_nodes)
    precision = _safe_divide(tp, tp + fp)
    recall = _safe_divide(tp, tp + fn)
    f1 = _safe_divide(2 * precision * recall, precision + recall)

    cluster_positive_nodes: dict[str, set[str]] = defaultdict(set)
    for node in positive_nodes:
        cluster_positive_nodes[clusters.get(node, "")].add(node)
    per_cluster_recall = {
        cluster_id: _safe_divide(
            len(nodes & predicted_nodes),
            len(nodes),
        )
        for cluster_id, nodes in sorted(cluster_positive_nodes.items())
    }

    has_positive_ground_truth = bool(positive_nodes)
    result: dict[str, Any] = {
        "ground_truth_node_count": len(labels),
        "ground_truth_positive_count": len(positive_nodes),
        "ground_truth_negative_count": len(negative_nodes),
        "predicted_unique_node_count": len(predicted_nodes),
        "duplicate_predictions_removed": duplicate_predictions_removed,
        "unknown_prediction_count": len(unknown_nodes),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "false_positive_rate": _safe_divide(
            fp,
            len(negative_nodes) + len(unknown_nodes),
        ),
        "false_positive_nodes": fp,
        "alert_count": len(predicted_nodes),
        "has_positive_ground_truth": has_positive_ground_truth,
        "negative_test_pass": (not has_positive_ground_truth and not predicted_nodes),
        "per_anomaly_cluster_recall": per_cluster_recall,
        "runtime_sec": runtime_sec,
    }
    return result


def evaluate_files(
    labels_path: Path,
    predictions_path: Path,
    runtime_sec: float | None = None,
) -> dict[str, Any]:
    labels, clusters = _read_labels(labels_path)
    predictions, duplicate_count = _read_predictions(predictions_path)
    return evaluate_sets(
        labels=labels,
        clusters=clusters,
        predicted_nodes=predictions,
        runtime_sec=runtime_sec,
        duplicate_predictions_removed=duplicate_count,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--runtime-sec", type=float)
    parser.add_argument("--output", type=Path, help="Optional JSON output path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = evaluate_files(args.labels, args.predictions, args.runtime_sec)
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()

