"""Rebuild the KL-weighted edge list defined in eth_2019.ipynb."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent
PROJECT = DATA.parents[2]
spec = importlib.util.spec_from_file_location(
    "antibenford_io", PROJECT / "methods" / "run_antibenford.py"
)
runner = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = runner
spec.loader.exec_module(runner)

source = DATA / "eth_jan2019.csv"
names, transfers, skipped = runner.read_transactions(source)
node_count = len(names)
u = np.frombuffer(transfers.sources, dtype=np.uint32).astype(np.int64)
v = np.frombuffer(transfers.targets, dtype=np.uint32).astype(np.int64)
digit = np.frombuffer(transfers.digits, dtype=np.uint8)
counts = np.bincount(9 * u + digit, minlength=9 * node_count)
counts += np.bincount(9 * v + digit, minlength=9 * node_count)
counts = counts.reshape(node_count, 9)
degree = counts.sum(axis=1)
probability = np.log10(1 + 1 / np.arange(1, 10, dtype=float))
node_kl = np.zeros(node_count)

for d in range(9):
    observed = counts[:, d] / degree
    positive = observed > 0
    node_kl[positive] += observed[positive] * np.log2(observed[positive] / probability[d])

keys = np.unique(node_count * np.minimum(u, v) + np.maximum(u, v))
left, right = np.divmod(keys, node_count)
weights = (100 * np.sqrt(node_kl[left] * node_kl[right])).astype(np.int64)
published = np.loadtxt(DATA / "eth2019_1month.edgelist", dtype=np.int64, skiprows=1)
published = published[np.argsort(published[:, 0] * node_count + published[:, 1])]
same_pairs = np.array_equal(left, published[:, 0]) and np.array_equal(right, published[:, 1])
global_counts = np.bincount(digit, minlength=9)
expected = len(digit) * probability
chi_square = float(np.sum((global_counts - expected) ** 2 / expected))
summary = {
    "input": source.name,
    "transactions": len(digit),
    "wallets": node_count,
    "undirected_edges": len(keys),
    "digit_counts": global_counts.tolist(),
    "global_chi2": chi_square,
    "global_psi": chi_square / node_count,
    "matches_author_pairs": same_pairs,
    "matches_author_weights": same_pairs and np.array_equal(weights, published[:, 2]),
}
if same_pairs:
    difference = weights - published[:, 2]
    summary["different_weight_edges"] = int(np.count_nonzero(difference))
    summary["max_integer_weight_difference"] = int(np.max(np.abs(difference)))

output = DATA / "eth2019_jan_notebook_kl.edgelist"
temp = output.with_suffix(".edgelist.part")
np.savetxt(temp, np.column_stack((left, right, weights)), fmt="%d",
           header=f"{node_count} {len(keys)}", comments="")
temp.replace(output)
report = DATA.parent / "eth_jan2019" / "raw_validation.json"
report.write_text(json.dumps(summary, indent=2) + "\n")
