import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from methods.run_antibenford import (
    BENFORD,
    build_graph,
    chi_square,
    densest_subgraph,
    detect,
    read_transactions,
)


class AntiBenfordTests(unittest.TestCase):
    def read_csv(self, rows):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "transactions.csv"
            path.write_text("source,target,amount\n" + "\n".join(rows) + "\n", encoding="utf-8")
            return read_transactions(path)

    def test_pearson_score(self):
        self.assertEqual(chi_square([0] * 9), 0.0)
        self.assertAlmostEqual(chi_square([10] + [0] * 8), 10 * (1 / BENFORD[0] - 1))

    def test_repeated_transactions_and_large_amounts(self):
        nodes, transactions, skipped = self.read_csv([
            "002,003,115792089237316195423570985008687907853269984665640564039457",
            "003,002,90",
            "002,003,90",
            "003,003,7",
        ])
        self.assertEqual(nodes, ["002", "003"])
        self.assertEqual(skipped, 1)
        neighbors, root_scores, global_counts = build_graph(transactions, len(nodes))
        self.assertEqual(neighbors, [{1}, {0}])
        self.assertEqual(global_counts, [1, 0, 0, 0, 0, 0, 0, 0, 2])
        self.assertEqual(root_scores, [math.sqrt(chi_square(global_counts))] * 2)

    def test_rejects_invalid_amounts(self):
        for amount in ("0", "-20", "1.2", "1e3"):
            with self.subTest(amount=amount), self.assertRaisesRegex(ValueError, "positive integer"):
                self.read_csv([f"a,b,{amount}"])

    def test_weighted_peeling_keeps_best_suffix(self):
        neighbors = [{1, 2}, {0, 2}, {0, 1, 3}, {2}, set()]
        self.assertEqual(
            densest_subgraph(neighbors, [3, 3, 3, 1, 1], bytearray([1] * 5)),
            ([0, 1, 2], 9.0),
        )

    def test_rejects_candidate_with_same_distribution_as_residual(self):
        nodes, transactions, _ = self.read_csv(["a,b,90", "b,a,90"])
        alerts, candidates, _ = detect(transactions, len(nodes), psi_ratio=2, max_clusters=None)
        self.assertEqual(alerts, [])
        self.assertFalse(candidates[0].accepted)
        self.assertEqual(candidates[0].psi, candidates[0].residual_psi)

    def test_rediscovers_next_cluster_on_residual(self):
        background = [30, 18, 12, 10, 8, 7, 6, 5, 4]
        rows = ["a,b,90"] * 25 + ["c,d,80"] * 15
        for pair in range(10):
            for digit, count in enumerate(background, start=1):
                rows.extend([f"u{pair},v{pair},{digit}"] * count)
        nodes, transactions, _ = self.read_csv(rows)
        alerts, candidates, global_counts = detect(transactions, len(nodes), 2, 2)
        self.assertEqual(
            [[nodes[node] for node in cluster] for cluster in alerts],
            [["a", "b"], ["c", "d"]],
        )
        self.assertEqual([candidate.transaction_count for candidate in candidates], [25, 15])
        residual_counts = global_counts.copy()
        residual_counts[-1] -= 25
        self.assertAlmostEqual(
            candidates[1].residual_psi, chi_square(residual_counts) / (len(nodes) - 2)
        )
