"""Shared I/O helpers for the baseline runners (HoloScope, EigenSpokes, FlowScope).

Each runner holds the authors' original algorithm code inline (marked
``# ORIGINAL``), unmodified apart from documented ``# [PATCH ...]`` lines.
This module only:

* reads ``source,target,amount`` CSVs,
* builds the source x target sparse matrix the original code expects,
* writes ``predictions.csv`` (``rank,node_id,score``) and ``run_info.json``
  under ``results/<method>/<dataset>/`` as required by the handoff contract.

Labels are never read here.
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import io
import json
import platform
import time
from pathlib import Path

import numpy as np
from scipy import sparse

METHODS_DIR = Path(__file__).resolve().parent
HANDOFF_DIR = METHODS_DIR.parent
REPO_ROOT = HANDOFF_DIR.parent
DATA_DIR = HANDOFF_DIR / "data"
DEFAULT_DATASETS = [
    "synthetic_size20",
    "synthetic_size50",
    "synthetic_size80",
    "synthetic_size110",
    "fixed_price_test",
    "fixed_price_chain_test",
]


def load_transactions(path: Path) -> tuple[list[str], list[str], list[int]]:
    src, dst, amt = [], [], []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        if [h.strip() for h in header[:3]] != ["source", "target", "amount"]:
            raise ValueError(f"{path}: expected header source,target,amount, got {header}")
        for row in reader:
            src.append(row[0])
            dst.append(row[1])
            amt.append(int(float(row[2])))
    return src, dst, amt


class BipartiteView:
    """Rows = distinct sources, columns = distinct targets.

    A node that both sends and receives appears once as a row and once as a
    column; predictions map both back to the same node_id.
    """

    def __init__(self, src: list[str], dst: list[str], binary: bool):
        self.row_ids, r = np.unique(np.asarray(src, dtype=object), return_inverse=True)
        self.col_ids, c = np.unique(np.asarray(dst, dtype=object), return_inverse=True)
        m = sparse.coo_matrix(
            (np.ones(len(r), dtype=np.float64), (r, c)),
            shape=(len(self.row_ids), len(self.col_ids)),
        ).tocsr()  # duplicates are summed -> transaction counts
        if binary:
            m.data[:] = 1.0
        m.eliminate_zeros()
        self.matrix = m

    def nodes(self, rows, cols) -> list[str]:
        out = [str(x) for x in self.row_ids[np.asarray(list(rows), dtype=int)]]
        out += [str(x) for x in self.col_ids[np.asarray(list(cols), dtype=int)]]
        return out


class NodeView:
    """One shared index over all accounts: square N x N matrix, entry (u, v) =
    total amount u sent to v. Used by FlowScope, which chains the same
    accounts as sources, middle accounts and destinations."""

    def __init__(self, src: list[str], dst: list[str], amt: list[int]):
        self.ids, inv = np.unique(np.asarray(src + dst, dtype=object), return_inverse=True)
        r, c = inv[: len(src)], inv[len(src):]
        n = len(self.ids)
        self.matrix = sparse.coo_matrix(
            (np.asarray(amt, dtype=np.float64), (r, c)), shape=(n, n)
        ).tocsr()  # duplicates summed
        self.matrix.eliminate_zeros()

    def nodes(self, *index_sets) -> list[str]:
        out, seen = [], set()
        for s in index_sets:
            for i in sorted(s):
                if i not in seen:
                    seen.add(i)
                    out.append(str(self.ids[i]))
        return out


def resolve_inputs(inputs: list[str]) -> list[Path]:
    if not inputs:
        return [DATA_DIR / f"{d}.csv" for d in DEFAULT_DATASETS]
    paths = []
    for item in inputs:
        p = Path(item)
        if not p.suffix:
            p = DATA_DIR / f"{item}.csv"
        if not p.exists():
            raise FileNotFoundError(p)
        paths.append(p)
    return paths


def base_parser(description: str) -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=description)
    ap.add_argument(
        "inputs",
        nargs="*",
        help="CSV paths or dataset names in data/ (default: the six benchmark datasets). "
        "Example: synthetic_size80 ../data/ethereum_clean.csv",
    )
    ap.add_argument("-k", "--blocks", type=int, default=3, help="number of blocks to extract (default 3)")
    ap.add_argument(
        "--output-root",
        type=Path,
        default=REPO_ROOT / "results",
        help="results root; files go to <root>/<method>/<dataset>/ (default: <repo>/results)",
    )
    ap.add_argument("--seed", type=int, default=0, help="seed for np.random and for the ARPACK start vector in svds (see seeded_svds)")
    ap.add_argument("--verbose", action="store_true", help="echo the original code's prints to the console")
    return ap


def write_outputs(out_dir: Path, blocks: list[dict], info: dict) -> int:
    """blocks: [{'nodes': [...], 'score': float, ...}] in rank order. First rank wins on duplicates."""
    out_dir.mkdir(parents=True, exist_ok=True)
    seen: set[str] = set()
    rows = []
    for rank, blk in enumerate(blocks, start=1):
        new = 0
        for node in blk["nodes"]:
            if node in seen:
                continue
            seen.add(node)
            rows.append((rank, node, blk.get("score", "")))
            new += 1
        blk["n_new_nodes"] = new
    with open(out_dir / "predictions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rank", "node_id", "score"])
        w.writerows(rows)
    info = dict(info)
    info["blocks"] = [{k: v for k, v in b.items() if k != "nodes"} for b in blocks]
    info["n_predicted_nodes"] = len(rows)
    info["python"] = platform.python_version()
    with open(out_dir / "run_info.json", "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2, default=_json_default)
    return len(rows)


def _json_default(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


@contextlib.contextmanager
def seeded_svds(seed: int):
    """Since SciPy 1.15, svds draws its ARPACK start vector from np.random.default_rng()
    when no rng/random_state/v0 is given, so np.random.seed no longer fixes it and the
    singular vectors (sign, and basis of near-equal singular values) change from run to
    run. The original code calls slin.svds(...) without those arguments; this wrapper
    supplies rng=default_rng(seed), restarted for each dataset, and changes nothing else."""
    import scipy.sparse.linalg as slin

    original = slin.svds
    rng = np.random.default_rng(seed)

    def svds(*a, **kw):
        if "v0" not in kw and "rng" not in kw and "random_state" not in kw and len(a) < 6:
            kw["rng"] = rng
        return original(*a, **kw)

    slin.svds = svds
    try:
        yield
    finally:
        slin.svds = original


def run_all(method: str, args, detect) -> None:
    """detect(src, dst, amt, args) -> (blocks, params). Timed from after CSV load
    until node sets exist (handoff runtime rule); writing files is excluded."""
    for path in resolve_inputs(args.inputs):
        dataset = path.stem
        src, dst, amt = load_transactions(path)
        np.random.seed(args.seed)
        log = io.StringIO()
        sink = contextlib.nullcontext() if args.verbose else contextlib.redirect_stdout(log)
        with sink, seeded_svds(args.seed):
            t0 = time.perf_counter()
            blocks, params = detect(src, dst, amt, args)
            wall = time.perf_counter() - t0
        runtime = params.pop("runtime_sec_override", wall)
        out_dir = args.output_root / method / dataset
        n = write_outputs(
            out_dir,
            blocks,
            {
                "method": method,
                "dataset": dataset,
                "input": str(path),
                "n_transactions": len(src),
                "runtime_sec": runtime,
                "runtime_sec_wall": wall,
                "params": params,
            },
        )
        if not args.verbose:
            (out_dir / "algo.log").write_text(log.getvalue(), encoding="utf-8")
        sizes = ", ".join(str(len(b["nodes"])) for b in blocks)
        print(f"[{method}] {dataset}: {n} nodes in {len(blocks)} block(s) [{sizes}] "
              f"runtime={runtime:.3f}s -> {out_dir}")
