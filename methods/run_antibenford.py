"""Find and score AntiBenford subgraphs in a transaction CSV."""

import argparse
import csv
import heapq
import json
import math
import time
from array import array
from dataclasses import asdict, dataclass
from pathlib import Path


BENFORD = tuple(math.log10(1 + 1 / digit) for digit in range(1, 10))


@dataclass
class Transactions:
    sources: array
    targets: array
    digits: bytearray

    @classmethod
    def empty(cls):
        return cls(array("I"), array("I"), bytearray())

    def __iter__(self):
        return zip(self.sources, self.targets, self.digits)


@dataclass
class Candidate:
    node_count: int
    transaction_count: int
    weighted_density: float
    chi_square: float
    psi: float
    residual_psi: float
    digit_counts: list[int]
    accepted: bool


def read_transactions(path: Path) -> tuple[list[str], Transactions, int]:
    node_indices: dict[str, int] = {}
    transactions = Transactions.empty()
    self_loops = 0
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle, strict=True)
        if next(reader, None) != ["source", "target", "amount"]:
            raise ValueError(f"{path}: expected header source,target,amount")
        for row in reader:
            if len(row) != 3:
                raise ValueError(f"{path}:{reader.line_num}: expected three columns")
            source, target, amount = row
            significant = amount.lstrip("0")
            if (
                not source or source != source.strip()
                or not target or target != target.strip()
                or not significant or not amount.isascii() or not amount.isdecimal()
            ):
                raise ValueError(
                    f"{path}:{reader.line_num}: expected node IDs and a positive integer amount"
                )
            if source == target:
                self_loops += 1
                continue
            transactions.sources.append(node_indices.setdefault(source, len(node_indices)))
            transactions.targets.append(node_indices.setdefault(target, len(node_indices)))
            transactions.digits.append(int(significant[0]) - 1)
    return list(node_indices), transactions, self_loops


def chi_square(counts: list[int]) -> float:
    total = sum(counts)
    if total == 0:
        return 0.0
    expected = (total * probability for probability in BENFORD)
    return math.fsum((count - mean) ** 2 / mean for count, mean in zip(counts, expected))


def build_graph(transactions: Transactions, node_count: int):
    neighbors: list[set[int]] = [set() for _ in range(node_count)]
    node_digits = [[0] * len(BENFORD) for _ in range(node_count)]
    digit_counts = [0] * len(BENFORD)
    for source, target, digit in transactions:
        neighbors[source].add(target)
        neighbors[target].add(source)
        node_digits[source][digit] += 1
        node_digits[target][digit] += 1
        digit_counts[digit] += 1
    score_roots = [math.sqrt(chi_square(counts)) for counts in node_digits]
    return neighbors, score_roots, digit_counts


def densest_subgraph(
    neighbors: list[set[int]], score_roots: list[float], remaining: bytearray
) -> tuple[list[int], float]:
    degrees = [
        math.fsum(score_roots[node] * score_roots[other] for other in adjacent)
        for node, adjacent in enumerate(neighbors)
    ]
    total_weight = math.fsum(degrees) / 2
    if total_weight == 0:
        return [], 0.0

    heap = [(degrees[node], node) for node, active in enumerate(remaining) if active]
    heapq.heapify(heap)
    nodes_left = len(heap)
    active = remaining.copy()
    removal_order = []
    best_start = 0
    best_density = total_weight / nodes_left

    while nodes_left > 2:
        degree, node = heapq.heappop(heap)
        if not active[node] or degree != degrees[node]:
            continue
        active[node] = 0
        removal_order.append(node)
        nodes_left -= 1
        total_weight -= degree
        for other in neighbors[node]:
            if active[other]:
                weight = score_roots[node] * score_roots[other]
                if weight:
                    degrees[other] = max(0.0, degrees[other] - weight)
                    heapq.heappush(heap, (degrees[other], other))
        density = total_weight / nodes_left
        if density > best_density:
            best_start = len(removal_order)
            best_density = density

    # Reconstruct the best suffix of the peeling order once.
    candidate = removal_order[best_start:] + [node for node, alive in enumerate(active) if alive]
    return sorted(candidate), best_density


def detect(
    transactions: Transactions, node_count: int, psi_ratio: float, max_clusters: int | None
) -> tuple[list[list[int]], list[Candidate], list[int]]:
    remaining = bytearray([1]) * node_count
    nodes_left = node_count
    alerts: list[list[int]] = []
    candidates: list[Candidate] = []
    global_counts = [0] * len(BENFORD)

    while transactions.digits:
        neighbors, score_roots, digit_counts = build_graph(transactions, node_count)
        if not candidates:
            global_counts = digit_counts
        nodes, density = densest_subgraph(neighbors, score_roots, remaining)
        del neighbors
        if not nodes:
            break
        in_candidate = bytearray(node_count)
        for node in nodes:
            in_candidate[node] = 1
        observed = [0] * len(BENFORD)
        for source, target, digit in transactions:
            if in_candidate[source] and in_candidate[target]:
                observed[digit] += 1

        residual_psi = chi_square(digit_counts) / nodes_left
        chi = chi_square(observed)
        psi = chi / len(nodes)
        accepted = psi > psi_ratio * residual_psi
        candidates.append(
            Candidate(len(nodes), sum(observed), density, chi, psi, residual_psi, observed, accepted)
        )
        if not accepted:
            break
        alerts.append(nodes)
        if len(alerts) == max_clusters:
            break

        for node in nodes:
            remaining[node] = 0
        nodes_left -= len(nodes)
        residual = Transactions.empty()
        for source, target, digit in transactions:
            if remaining[source] and remaining[target]:
                residual.sources.append(source)
                residual.targets.append(target)
                residual.digits.append(digit)
        transactions = residual

    return alerts, candidates, global_counts


def save_plot(path: Path, global_counts: list[int], candidates: list[Candidate]) -> None:
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    def percentages(counts: list[int]) -> list[float]:
        total = sum(counts)
        return [count * 100 / total if total else 0.0 for count in counts]

    accepted = [candidate for candidate in candidates if candidate.accepted]
    panels = accepted or [None]
    digits = range(1, 10)
    fig, axes = plt.subplots(
        len(panels), 1, figsize=(8, 2.8 * len(panels)), squeeze=False,
        sharey=True, layout="constrained",
    )
    for rank, (axis, candidate) in enumerate(zip(axes[:, 0], panels), start=1):
        axis.bar([digit - 0.24 for digit in digits], [p * 100 for p in BENFORD], 0.24,
                 label="Benford", color="#686d76")
        axis.bar(digits, percentages(global_counts), 0.24,
                 label="Toàn mạng", color="#207597")
        if candidate is not None:
            axis.bar([digit + 0.24 for digit in digits], percentages(candidate.digit_counts),
                     0.24, label=f"Cụm {rank}", color="#b04725")
            transaction_count = f"{candidate.transaction_count:,}".replace(",", ".")
            axis.set_title(f"Cụm {rank} · {transaction_count} giao dịch")
        axis.set_xticks(list(digits))
        axis.set_ylabel("Tỷ lệ (%)")
        axis.legend()
    axes[-1, 0].set_xlabel("Chữ số đầu")
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--psi-ratio", type=float, default=2.0)
    parser.add_argument("--max-clusters", type=int, help="Default is unlimited.")
    parser.add_argument("--plot", action="store_true", help="Write the digit distribution PNG.")
    args = parser.parse_args()
    if not math.isfinite(args.psi_ratio) or args.psi_ratio <= 1:
        parser.error("--psi-ratio must be finite and greater than 1")
    if args.max_clusters is not None and args.max_clusters < 1:
        parser.error("--max-clusters must be a positive integer")
    try:
        node_ids, transactions, self_loops = read_transactions(args.input)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))

    started = time.perf_counter()
    alerts, candidates, digit_counts = detect(
        transactions, len(node_ids), args.psi_ratio, args.max_clusters
    )
    predictions = [
        (rank, node_ids[node])
        for rank, nodes in enumerate(alerts, start=1)
        for node in nodes
    ]
    runtime = time.perf_counter() - started

    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "predictions.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["rank", "node_id"])
        writer.writerows(predictions)

    global_chi = chi_square(digit_counts)
    summary = {
        "dataset": args.input.stem,
        "psi_ratio": args.psi_ratio,
        "max_clusters": args.max_clusters,
        "runtime_sec": runtime,
        "node_count": len(node_ids),
        "transaction_count": len(transactions.digits),
        "self_loops_skipped": self_loops,
        "chi_square": global_chi,
        "psi": global_chi / len(node_ids) if node_ids else 0.0,
        "digit_counts": digit_counts,
        "accepted_cluster_count": len(alerts),
        "alert_count": len(predictions),
        "candidates": [asdict(candidate) for candidate in candidates],
    }
    (args.output_dir / "run_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    if args.plot:
        save_plot(args.output_dir / "digit_distribution.png", digit_counts, candidates)


if __name__ == "__main__":
    main()
