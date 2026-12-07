"""Benford-only and Density-only ablations of AntiBenford (Chen & Tsourakakis, KDD 2022).

Code source: tsourakakis-lab/antibenford-subgraphs @ 1057e46 (Tianyi Chen, Charalampos E. Tsourakakis).
Every changed line is marked "# [PATCH ...]"; functions the runner never calls were removed.

AntiBenford scores every node with the chi-square deviation s(u) of the first
digits of its transactions from Benford's law, weights every edge from s(u),
s(v) and greedily peels the densest weighted subgraph (top-3, nodes removed
between passes). Each ablation removes one of the two signals:

  benford_only  keeps the Benford signal, drops the graph structure:
                s(u) from the original node_chisquare (undirected, 8 dof),
                nodes ranked by s(u), alert = chi-square p-value < alpha / n
                (Bonferroni). Output is a node ranking (rank = node rank).
  density_only  keeps the structure, drops the Benford signal: the original
                several_peel_weighted with every node score set to 1, so every
                edge weighs 1 and the peeling is the plain densest-subgraph
                greedy on the same engine AntiBenford uses. Top-k blocks.

The graph is undirected and every transaction is one edge (repeated
transactions between two accounts are parallel edges), the same rule on every
dataset.

Usage (from repo root):
  python methods/run_ablations.py                  # both ablations, 6 benchmark sets
  python methods/run_ablations.py --method density_only synthetic_size80
  python methods/run_ablations.py data/ethereum_clean.csv

Ablation study (AntiBenford vs. both ablations, raw and thresholded, tables and
figures; see the ABLATION STUDY block near the end of this file):
  python methods/run_ablations.py --study                      # 6 benchmark sets
  python methods/run_ablations.py --study data/ethereum_clean.csv
  python methods/run_ablations.py --study --simple data/ethereum_clean.csv
"""
import sys
from pathlib import Path

# shared runner helpers (_common.py) live with the baselines in AntiBenford_Data_Handoff_v2/methods/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "AntiBenford_Data_Handoff_v2" / "methods"))
from _common import base_parser, run_all  # noqa: E402


# ============================================================================
# ORIGINAL: antibenford-subgraphs @ 1057e46 (Tianyi Chen, Charalampos E. Tsourakakis) -- fibheap.py
# ============================================================================
class FibonacciHeap:

    # internal node class
    class Node:
        def __init__(self, key, value):
            self.key = key
            self.value = value
            self.parent = self.child = self.left = self.right = None
            self.degree = 0
            self.mark = False

    # function to iterate through a doubly linked list
    def iterate(self, head):
        node = stop = head
        flag = False
        while True:
            if node == stop and flag is True:
                break
            elif node == stop:
                flag = True
            yield node
            node = node.right

    # pointer to the head and minimum node in the root list
    root_list, min_node = None, None

    # maintain total node count in full fibonacci heap
    total_nodes = 0


    # extract (delete) the min node from the heap in O(log n) time
    # amortized cost analysis can be found here (http://bit.ly/1ow1Clm)
    def extract_min(self):
        z = self.min_node
        if z is not None:
            if z.child is not None:
                # attach child nodes to root list
                children = [x for x in self.iterate(z.child)]
                for i in range(0, len(children)):
                    self.merge_with_root_list(children[i])
                    children[i].parent = None
            self.remove_from_root_list(z)
            # set new min node in heap
            if z == z.right:
                self.min_node = self.root_list = None
            else:
                self.min_node = z.right
                self.consolidate()
            self.total_nodes -= 1
        return z

    # insert new node into the unordered root list in O(1) time
    # returns the node so that it can be used for decrease_key later
    def insert(self, key, value=None):
        n = self.Node(key, value)
        n.left = n.right = n
        self.merge_with_root_list(n)
        if self.min_node is None or n.key < self.min_node.key:
            self.min_node = n
        self.total_nodes += 1
        return n

    # modify the key of some node in the heap in O(1) time
    def decrease_key(self, x, k):
        if k > x.key:
            self.increase_key(x, k)
            return None
        x.key = k
        y = x.parent
        if y is not None and x.key < y.key:
            self.cut(x, y)
            self.cascading_cut(y)
        if x.key < self.min_node.key:
            self.min_node = x

    def increase_key(self, x, k):

        while x.child != None:
            child = x.child
            self.remove_from_child_list(x, child)
            # if child.right == child:
            #     x.child = None
            # else:
            #     x.child = child.right
            self.merge_with_root_list(child)
            child.parent = None

        x.degree = 0
        x.key = k
        parent = x.parent
        if parent != None:
            self.cut(x, parent)
            self.cascading_cut(parent)
        else:
            if self.min_node == x:
                right = x.right
                while right != x:
                    if self.min_node.key > right.key:
                        self.min_node = right
                    right = right.right



    # if a child node becomes smaller than its parent node we
    # cut this child node off and bring it up to the root list
    def cut(self, x, y):
        self.remove_from_child_list(y, x)
        y.degree -= 1
        self.merge_with_root_list(x)
        x.parent = None
        x.mark = False

    # cascading cut of parent node to obtain good time bounds
    def cascading_cut(self, y):
        z = y.parent
        if z is not None:
            if y.mark is False:
                y.mark = True
            else:
                self.cut(y, z)
                self.cascading_cut(z)

    # combine root nodes of equal degree to consolidate the heap
    # by creating a list of unordered binomial trees
    def consolidate(self):
        A = [None] * self.total_nodes
        nodes = [w for w in self.iterate(self.root_list)]
        for w in range(0, len(nodes)):
            x = nodes[w]
            d = x.degree
            while A[d] != None:
                y = A[d]
                if x.key > y.key:
                    temp = x
                    x, y = y, temp
                self.heap_link(y, x)
                A[d] = None
                d += 1
            A[d] = x
        # find new min node - no need to reconstruct new root list below
        # because root list was iteratively changing as we were moving
        # nodes around in the above loop
        for i in range(0, len(A)):
            if A[i] is not None:
                if A[i].key <= self.min_node.key:
                    self.min_node = A[i]

    # actual linking of one node to another in the root list
    # while also updating the child linked list
    def heap_link(self, y, x):
        self.remove_from_root_list(y)
        y.left = y.right = y
        self.merge_with_child_list(x, y)
        x.degree += 1
        y.parent = x
        y.mark = False

    # merge a node with the doubly linked root list
    def merge_with_root_list(self, node):
        if self.root_list is None:
            self.root_list = node
        else:
            node.right = self.root_list.right
            node.left = self.root_list
            self.root_list.right.left = node
            self.root_list.right = node

    # merge a node with the doubly linked child list of a root node
    def merge_with_child_list(self, parent, node):
        if parent.child is None:
            parent.child = node
        else:
            node.right = parent.child.right
            node.left = parent.child
            parent.child.right.left = node
            parent.child.right = node

    # remove a node from the doubly linked root list
    def remove_from_root_list(self, node):
        if node == self.root_list:
            self.root_list = node.right
        node.left.right = node.right
        node.right.left = node.left

    # remove a node from the doubly linked child list
    def remove_from_child_list(self, parent, node):
        if parent.child == parent.child.right:
            parent.child = None
        elif parent.child == node:
            parent.child = node.right
            node.right.parent = parent
        node.left.right = node.right
        node.right.left = node.left


# ============================================================================
# ORIGINAL: antibenford-subgraphs @ 1057e46 -- peel_by_motif.py
# ============================================================================
# [PATCH inline] `from fibheap import FibonacciHeap as FibHeap` -> class defined above
FibHeap = FibonacciHeap  # [PATCH inline]
import numpy as np
from scipy.stats import chisquare
# [PATCH unused] networkx, matplotlib, random, pandas imports removed

class Node:
    def __init__(self, node_id, motif_types):
        self.nodeId = node_id
        self.motif_list = [dict() for i in range(motif_types)]  # [PATCH perf] list -> insertion-ordered dict: O(1) removal, same iteration order


def count_occ(l, dist_len, adjust_idx=0):
    result = [0 for i in range(dist_len)]
    for e in l:
        result[e-adjust_idx] += 1
    return result


def node_chisquare(edgelist, node_num, dist, adjust_idx=1, directed='both', diff_func='chi'):
    '''
    edgelist: list of edges. Each item is a tuple contains (node_from, node_to, edge_weight) representing a weighted edge.
    node_num: number of nodes.
    dist: list of float sum to 1, describe the distribution used to calculate the chi square statistic. 
    '''
    node_induced_dist = [[] for i in range(node_num)]
    node_chis = []
    for edge in edgelist:
        if directed=='both' or directed=='out':
            node_induced_dist[edge[0]].append(edge[2])
        if directed=='both' or directed=='in':
            node_induced_dist[edge[1]].append(edge[2])
#             G[node][neighbor]['weight']
    for node_dist in node_induced_dist:
        count_dist = count_occ(node_dist, len(dist), adjust_idx)
#        get the chi square statistic, the higher it is, more abnormal the node is
        if diff_func=='chi':
            node_chis.append(chisquare(count_dist, sum(count_dist)*np.array(dist))[0])
        elif diff_func=='kl':
            node_chis.append(kl_divergence(np.array(count_dist)/sum(count_dist), np.array(dist)))
    return node_chis

# peeling algorithm similar to peel_by_motif, but take weighted edges as input.
def peel_by_edge(node_dict, fib_heap, edge_list, least_nodes, log=True, log_interval=1):
    total_degree = sum([edge[-1] for edge in edge_list])
    n = node_dict.__len__()
    avg_degree = (float)(total_degree) / n
    node_list = list(node_dict.keys())
    max_avg = avg_degree
    S_size = n

    for i in range(n - least_nodes):

        # find min node from graph (remove from heap)
        node_to_remove = fib_heap.extract_min().value

        for motif_type_index in range(len(node_dict[node_to_remove][0].motif_list)):
            for edge_index in node_dict[node_to_remove][0].motif_list[motif_type_index]:
                total_degree -= edge_list[edge_index][-1]
                for each_node in edge_list[edge_index][:-1]:
                    if each_node!= node_to_remove:
                        fib_heap.decrease_key(node_dict[each_node][1], node_dict[each_node][1].key-edge_list[edge_index][-1])
                        try:
                            del node_dict[each_node][0].motif_list[motif_type_index][edge_index]  # [PATCH perf] was list.remove(edge_index)
                        except KeyError:  # [PATCH perf] dict raises KeyError, list raised ValueError
                            pass

        del node_dict[node_to_remove]
    
        avg_degree = (float)(total_degree) / (n - i - 1)
        
        if max_avg < avg_degree:
            max_avg = avg_degree
            node_list = list(node_dict.keys())
            S_size = n - i - 1
        if log and i%log_interval==0:
            print('iteration', i, 'to remove node', node_to_remove)
            print(fib_heap.total_nodes, avg_degree, max_avg)
    return max_avg, node_list, S_size

# init function for peel_by_edge.
def init_heap_dict_weighted(edgelist):
    node_d = dict()
    fibheap = FibHeap()
    motif_types = 1
    for m_index in range(len(edgelist)):
        edge = edgelist[m_index]
    #     G.add_edge(edge[0], edge[1], weight=edge[2])
        for n in edge[:-1]:
            if n not in node_d:
                node_d[n] = (Node(n, motif_types), fibheap.insert(edge[-1], n))
            else:
                fibheap.decrease_key(node_d[n][1], node_d[n][1].key+edge[-1])
            node_d[n][0].motif_list[0][m_index] = None  # [PATCH perf] was .append(m_index)

    return node_d, fibheap 

def several_peel_weighted(edges, node_chisquares, peel_times=3, log=True, weight_by='average'):
    pairs = []
    removed_nodes = []
    for edge in edges:
        if weight_by=='average':
            weight = np.average([node_chisquares[i] for i in edge])
        elif weight_by=='product':
            weight = np.prod([node_chisquares[i] for i in edge])
        elif weight_by=='sum':
            weight = sum([node_chisquares[i] for i in edge])
        temp_e = list(edge)
        temp_e.append(weight)
        pairs.append(temp_e)
    for i in range(peel_times):
        if not pairs:  # [PATCH guard] graph exhausted: original divides by zero in peel_by_edge
            break  # [PATCH guard]
    #     print('!!', len(pairs[0][0]))
        node_d, fibheap = init_heap_dict_weighted(pairs)
        results = peel_by_edge(node_d, fibheap, pairs, 1, log=log, log_interval=10000)
#         results = peel_by_motif(node_d, fibheap, pairs, 1, False)
#         H = G.subgraph(results[1])
        if log:
            print(results[1])
        removed_nodes.append(results[1])

        found = set(results[1])  # [PATCH perf] hoisted: original rebuilt set(results[1]) for every pair
        new_pairs = []
        for pair in pairs:
            if len(set(pair[:-1]) & found)>0:  # [PATCH bug] was set(pair): the weight (e.g. 1.0) compared equal to node id 1
                continue
            else:
                new_pairs.append(pair)
        #         print(len(temp_motif_list))
        pairs = new_pairs
    return removed_nodes


# ============================================================================
# ORIGINAL: antibenford-subgraphs @ 1057e46 -- utils.py
# ============================================================================
def get_start_digit(v):
    if v==0:
        return 0
    if v<0:
    	v = -v
    while v<1:
        v = v*10
    return int(str(v)[:1])

# ============================================================================
# RUNNER (benchmark I/O and reporting only; the detection is the original code above)
# ============================================================================
import math
import time

from scipy.stats import chi2 as chi2_dist

BENFORD = [math.log10(1 + 1 / d) for d in range(1, 10)]
METHODS = ("benford_only", "density_only")


def build_graph(src, dst, amt):
    """Index accounts in order of first appearance; edge = (u, v, first digit)."""
    ids = {}
    edges = []
    for s, t, a in zip(src, dst, amt):
        d = get_start_digit(a)
        if d == 0:  # amount 0 has no first digit; the benchmark amounts are all positive
            continue
        u = ids.setdefault(s, len(ids))
        v = ids.setdefault(t, len(ids))
        edges.append((u, v, d))
    return list(ids), edges


def subgraph_stats(nodes, edges, n_total, m_total):
    """Induced edges of a node set: density e/|S|, chi-square vs Benford, psi = chi2/|S|, digits 1-9."""
    S = set(nodes)
    hist = [0] * 9
    for u, v, d in edges:
        if u in S and v in S:
            hist[d - 1] += 1
    e = sum(hist)
    stat = float(chisquare(hist, e * np.array(BENFORD))[0]) if e else 0.0
    rho = e / len(S) if S else 0.0
    return {
        "size": len(S),
        "edges": e,
        "density": rho,
        "density_ratio": rho / (m_total / n_total),
        "avg_degree": 2 * rho,
        "chi2": stat,
        "psi": stat / len(S) if S else 0.0,
        "pvalue": float(chi2_dist.sf(stat, 8)) if e else 1.0,
        "digit_hist": hist,
    }


def detect_benford_only(src, dst, amt, args):
    t0 = time.perf_counter()
    names, edges = build_graph(src, dst, amt)
    n = len(names)
    scores = node_chisquare(edges, n, BENFORD, adjust_idx=1, directed="both", diff_func="chi")
    pvalues = chi2_dist.sf(scores, 8)
    cutoff = args.alpha / n
    order = sorted(range(n), key=lambda i: -scores[i])  # stable: ties keep first-appearance order
    alerted = [i for i in order if pvalues[i] < cutoff]
    runtime = time.perf_counter() - t0

    blocks = [{"nodes": [names[i]], "score": float(scores[i]), "pvalue": float(pvalues[i])} for i in alerted]
    params = {
        "runtime_sec_override": runtime,
        "alpha": args.alpha,
        "bonferroni_cutoff": cutoff,
        "n_nodes": n,
        "n_edges": len(edges),
        "rank_meaning": "node rank by s(u), descending",
        "alerted_subgraph": subgraph_stats(alerted, edges, n, len(edges)),
        "whole_graph": subgraph_stats(range(n), edges, n, len(edges)),
        "source": "antibenford-subgraphs @ 1057e46: node_chisquare, get_start_digit",
    }
    return blocks, params


def detect_density_only(src, dst, amt, args):
    t0 = time.perf_counter()
    names, edges = build_graph(src, dst, amt)
    n = len(names)
    found = several_peel_weighted([(u, v) for u, v, _ in edges], [1.0] * n,
                                  peel_times=args.blocks, log=False, weight_by="average")
    runtime = time.perf_counter() - t0

    blocks = []
    for node_idx in found:
        st = subgraph_stats(node_idx, edges, n, len(edges))
        if st["density_ratio"] < args.min_density_ratio:
            continue
        blocks.append({"nodes": [names[i] for i in node_idx], "score": st["density"], **st})
    params = {
        "runtime_sec_override": runtime,
        "blocks": args.blocks,
        "min_density_ratio": args.min_density_ratio,
        "n_blocks_found": len(found),
        "n_nodes": n,
        "n_edges": len(edges),
        "edge_weight": "1 (several_peel_weighted with every node score = 1, weight_by='average')",
        "whole_graph": subgraph_stats(range(n), edges, n, len(edges)),
        "source": "antibenford-subgraphs @ 1057e46: several_peel_weighted, init_heap_dict_weighted, peel_by_edge, FibonacciHeap",
    }
    return blocks, params


DETECT = {"benford_only": detect_benford_only, "density_only": detect_density_only}


# ============================================================================
# ABLATION STUDY (--study): AntiBenford (AB) vs. the two ablations, raw and thresholded
# ============================================================================
# Not part of the original code. Runs the full comparison on the same engine:
#
#   AB       AntiBenford: edge weight sqrt(s(u) s(v)), weighted peeling, top-k
#            node-disjoint blocks (peel_by_edge, nodes removed between passes).
#   AB-thm2  same blocks as AB; alerts also need average degree >= ln n
#            (the Omega(log n) regime of Theorem 2 / Corollary 1, constant 1).
#   B-only   nodes ranked by s(u). raw: the next |S_r| nodes for each AB block r
#            (same alert budget as AB); thresholded: p-value < alpha / n.
#   D-only   unit-weight peeling, top-k blocks.
#
# Modes: raw reports every block; thresholded reports a block only if it passes
#   AB, AB-thm2  psi(S) > e(S)/|S| (Corollary 1) and chi-square p-value < alpha
#   D-only       e(S)/|S| >= 2 x e(V)/|V|
#
# --simple: peel on the simple graph (one edge per account pair, however many
# transactions); s(u) and chi2(S) still use every transaction, and the degree /
# density thresholds count pairs. Meant for Ethereum, where pairs repeating
# thousands of transactions otherwise win every peeling pass.
#
# Output (default <repo>/results/ablation_study[_simple]/):
#   <method>/<mode>/<dataset>/predictions.csv, metrics.json
#   raw_runs.csv, digit_counts.csv    (merged across runs, keyed by dataset)
#   tables/ablation_table.md|.tex, tables/per_cluster_recall.md
#   figures/f1_vs_size.png, negative_alerts.png, psi_vs_density.png,
#           digit_hist_grid.png, digit_hist_<dataset>.png
import csv
import importlib.util
import json
from pathlib import Path

from _common import HANDOFF_DIR, load_transactions, resolve_inputs

STUDY_METHODS = ["AB", "AB-thm2", "B-only", "D-only"]
STUDY_MODES = ["raw", "thresholded"]
DENSITY_FACTOR = 2.0
LABEL_FILE = {"fixed_price_test": "fixed_price_labels.csv", "fixed_price_chain_test": "fixed_price_chain_labels.csv"}
SYN = ["synthetic_size20", "synthetic_size50", "synthetic_size80", "synthetic_size110"]
NEG = ["fixed_price_test", "fixed_price_chain_test"]
SHORT = {"synthetic_size20": "Syn-20", "synthetic_size50": "Syn-50", "synthetic_size80": "Syn-80",
         "synthetic_size110": "Syn-110", "fixed_price_test": "Fixed-price (phở)",
         "fixed_price_chain_test": "Fixed-price chain", "ethereum_clean": "Ethereum"}


def _load_evaluator():
    spec = importlib.util.spec_from_file_location("handoff_evaluate", HANDOFF_DIR / "src" / "evaluate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def study_stats(nodes, edges, n, m):
    """Induced transactions of a node set: density, chi2 / psi / p-value / MAD vs Benford,
    digits 1-9, and the same counts on distinct account pairs."""
    S = set(nodes)
    hist = np.zeros(9, dtype=int)
    pairs = set()
    for u, v, d in edges:
        if u in S and v in S:
            hist[d - 1] += 1
            pairs.add((u, v) if u < v else (v, u))
    e = int(hist.sum())
    exp = e * np.array(BENFORD)
    c2 = float(((hist - exp) ** 2 / exp).sum()) if e else 0.0
    size = len(S)
    rho = e / size if size else 0.0
    return {
        "size": size, "edges": e, "density": rho, "avg_degree": 2 * rho,
        "density_ratio": rho / (m / n) if size else 0.0,
        "pairs": len(pairs), "pair_density": len(pairs) / size if size else 0.0,
        "pair_avg_degree": 2 * len(pairs) / size if size else 0.0,
        "chi2": c2, "psi": c2 / size if size else 0.0,
        "pvalue": float(chi2_dist.sf(c2, 8)) if e else 1.0,
        "mad": float(np.abs(hist / e - np.array(BENFORD)).mean()) if e else 0.0,
        "digit_hist": hist.tolist(),
    }


def peel_top_k(weighted_edges, k, tag=""):
    """Top-k node-disjoint densest subgraphs: the loop of several_peel_weighted with
    caller-supplied edge weights (an edge leaves when either endpoint was found)."""
    pairs = [list(e) for e in weighted_edges if e[-1] > 0]
    out = []
    for i in range(k):
        if not pairs:
            break
        t = time.perf_counter()
        node_d, heap = init_heap_dict_weighted(pairs)
        _, nodes, _ = peel_by_edge(node_d, heap, pairs, 1, log=False)
        out.append(list(nodes))
        found = set(nodes)
        pairs = [p for p in pairs if p[0] not in found and p[1] not in found]
        if len(pairs) > 100000:
            print(f"    {tag} pass {i + 1}: |S|={len(nodes)} ({time.perf_counter() - t:.1f}s), {len(pairs)} edges left",
                  flush=True)
    return out


def _write_predictions(path, ranked_sets, names):
    path.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["rank", "node_id"])
        for r, nodes in enumerate(ranked_sets, 1):
            for x in nodes:
                if x not in seen:
                    seen.add(x)
                    w.writerow([r, names[x]])
    return len(seen)


def study_dataset(path, args, out, evaluator, rows, digit_rows):
    ds = path.stem
    src, dst, amt = load_transactions(path)
    names, edges = build_graph(src, dst, amt)
    n, m = len(names), len(edges)
    upairs = sorted({(u, v) if u < v else (v, u) for u, v, _ in edges})
    peel_edges = upairs if args.simple else [(u, v) for u, v, _ in edges]
    print(f"[{ds}] nodes={n} edges={m} pairs={len(upairs)} peel on {'pairs' if args.simple else 'transactions'}",
          flush=True)

    t0 = time.perf_counter()
    scores = np.nan_to_num(np.asarray(
        node_chisquare(edges, n, BENFORD, adjust_idx=1, directed="both", diff_func="chi"), dtype=float))
    t_scores = time.perf_counter() - t0

    t0 = time.perf_counter()
    ab = peel_top_k([(u, v, math.sqrt(scores[u] * scores[v])) for u, v in peel_edges], args.blocks, "AB")
    t_ab = t_scores + time.perf_counter() - t0
    t0 = time.perf_counter()
    d_only = peel_top_k([(u, v, 1.0) for u, v in peel_edges], args.blocks, "D-only")
    t_d = time.perf_counter() - t0
    t0 = time.perf_counter()
    order = np.argsort(-scores, kind="stable")
    b_raw, pos = [], 0
    for s in ab:
        b_raw.append([int(x) for x in order[pos:pos + len(s)]])
        pos += len(s)
    t_b = t_scores + time.perf_counter() - t0

    deg = np.zeros(n, dtype=int)
    for u, v, _ in edges:
        deg[u] += 1
        deg[v] += 1
    pv = chi2_dist.sf(scores, 8)
    b_thr = [int(i) for i in order if deg[i] > 0 and pv[i] < args.alpha / n]
    deg_key = "pair_avg_degree" if args.simple else "avg_degree"
    whole_pd = len(upairs) / n

    def alert_ab(st):
        return st["psi"] > st["density"] and st["pvalue"] < args.alpha

    def alert(method, st):
        if method == "AB":
            return alert_ab(st)
        if method == "AB-thm2":
            return alert_ab(st) and st[deg_key] >= math.log(n)
        ratio = st["pair_density"] / whole_pd if args.simple else st["density_ratio"]
        return ratio >= DENSITY_FACTOR  # D-only

    runs = {"AB": (ab, t_ab), "AB-thm2": (ab, t_ab), "B-only": (b_raw, t_b), "D-only": (d_only, t_d)}
    label_path = HANDOFF_DIR / "labels" / LABEL_FILE.get(ds, f"{ds}_labels.csv")
    labelled = label_path.exists()
    whole = np.bincount([d for _, _, d in edges], minlength=10)[1:10]
    digit_rows.append({"dataset": ds, "series": "Whole graph", **{str(d): int(whole[d - 1]) for d in range(1, 10)}})

    for method in STUDY_METHODS:
        sets, rt = runs[method]
        stats = [study_stats(s, edges, n, m) for s in sets]
        if method == "B-only":
            thr = [b_thr] if b_thr else []
        else:
            thr = [s for s, st in zip(sets, stats) if alert(method, st)]
        for mode, ranked in (("raw", sets), ("thresholded", thr)):
            d = out / method / mode / ds
            n_alert = _write_predictions(d / "predictions.csv", ranked, names)
            if labelled:
                metrics = evaluator.evaluate_files(label_path, d / "predictions.csv", rt)
            else:
                metrics = {"alert_count": n_alert, "runtime_sec": rt}
            metrics["subgraphs"] = [{"rank": r, "top_nodes": [names[x] for x in s[:10]],
                                     **study_stats(s, edges, n, m)} for r, s in enumerate(ranked, 1)]
            (d / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            union = sorted({x for s in ranked for x in s})
            ust = study_stats(union, edges, n, m)
            # digit histogram of the alerted set: raw; B-only raw on unlabelled data is
            # size-matched to AB and has no edges between its nodes, so take its thresholded set
            if (mode == "raw") != (method == "B-only" and not labelled):
                digit_rows.append({"dataset": ds, "series": method,
                                   **{str(k): ust["digit_hist"][k - 1] for k in range(1, 10)}})
            if labelled:
                rows.append({
                    "dataset": ds, "method": method, "mode": mode,
                    "precision": metrics["precision"], "recall": metrics["recall"], "f1": metrics["f1"],
                    "tp": metrics["tp"], "fp": metrics["fp"], "alerts": metrics["alert_count"],
                    "negative_test_pass": metrics["negative_test_pass"] if not metrics["has_positive_ground_truth"] else "",
                    "n_subgraphs": len(ranked), "size": ust["size"], "edges": ust["edges"], "density": ust["density"],
                    "chi2": ust["chi2"], "psi": ust["psi"],
                    "psi_gt_density": f"{sum(sg['psi'] > sg['density'] for sg in metrics['subgraphs'])}/{len(ranked)}",
                    "runtime_sec": rt, "per_cluster_recall": json.dumps(metrics["per_anomaly_cluster_recall"]),
                })
                print(f"  {method:7s} {mode:11s} alerts={metrics['alert_count']:4d} P={metrics['precision']:.2f} "
                      f"R={metrics['recall']:.2f} F1={metrics['f1']:.2f} FP={metrics['fp']:3d} t={rt:.2f}s")
            else:
                print(f"  {method:7s} {mode:11s} alerts={n_alert:5d} blocks={len(ranked)} t={rt:.1f}s")


def _read_csv(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _merge_csv(path, new_rows, datasets):
    """Keep rows of datasets not re-run, replace the rest, keep dataset order stable."""
    rows = [r for r in _read_csv(path) if r["dataset"] not in datasets] + new_rows
    if not rows:
        return
    order = SYN + NEG
    rows.sort(key=lambda r: order.index(r["dataset"]) if r["dataset"] in order else len(order))
    fields = list(dict.fromkeys(k for r in rows for k in r))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------- tables
def _f(x):
    return float(x) if x not in ("", None) else float("nan")


def make_tables(out):
    rows = _read_csv(out / "raw_runs.csv")
    if not rows:
        return
    tdir = out / "tables"
    tdir.mkdir(parents=True, exist_ok=True)
    head = ["Dataset", "Mode", "Method", "P", "R", "F1", "FP", "Alerts", "Pass", "|S|",
            "e(S)/|S|", "χ²(S)", "ψ(S)", "#sub ψ>e/|S|", "Time (s)"]
    md = ["| " + " | ".join(h.replace("|", "\\|") for h in head) + " |", "|" + "---|" * len(head)]
    tex = [r"\begin{tabular}{lllrrrrrlrrrrlr}", r"\toprule",
           " & ".join(h.replace("|", r"$|$").replace("χ²", r"$\chi^2$").replace("ψ", r"$\psi$")
                      .replace(">", r"$>$") for h in head) + r" \\", r"\midrule"]
    datasets = list(dict.fromkeys(r["dataset"] for r in rows))
    for mode in STUDY_MODES:
        for ds in datasets:
            group = [r for r in rows if r["dataset"] == ds and r["mode"] == mode]
            neg = ds in NEG
            best = max(_f(r["f1"]) for r in group) if not neg else None
            for r in group:
                f1 = f"{_f(r['f1']):.3f}"
                if not neg and _f(r["f1"]) == best and best > 0:
                    f1 = f"**{f1}**"
                cells = [SHORT.get(ds, ds), mode, r["method"],
                         "–" if neg else f"{_f(r['precision']):.3f}", "–" if neg else f"{_f(r['recall']):.3f}",
                         "–" if neg else f1, r["fp"], r["alerts"],
                         ("✔" if r["negative_test_pass"] == "True" else "✘") if neg else "–",
                         r["size"], f"{_f(r['density']):.2f}", f"{_f(r['chi2']):.1f}", f"{_f(r['psi']):.2f}",
                         r["psi_gt_density"], f"{_f(r['runtime_sec']):.2f}"]
                md.append("| " + " | ".join(str(c) for c in cells) + " |")
                tex.append(" & ".join(str(c).replace("**", "").replace("✔", r"\checkmark")
                                      .replace("✘", r"$\times$").replace("–", "--") for c in cells) + r" \\")
        tex.append(r"\midrule")
    tex[-1] = r"\bottomrule"
    tex.append(r"\end{tabular}")
    (tdir / "ablation_table.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (tdir / "ablation_table.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")
    md2 = ["| Dataset | Method | Mode | Recall digit-1 cluster | digit-2 | digit-3 | F1 |", "|---|---|---|---|---|---|---|"]
    for mode in STUDY_MODES:
        for ds in [d for d in datasets if d in SYN]:
            for r in [x for x in rows if x["dataset"] == ds and x["mode"] == mode]:
                vals = [f"{v:.2f}" for _, v in sorted(json.loads(r["per_cluster_recall"]).items())]
                md2.append(f"| {SHORT[ds]} | {r['method']} | {mode} | " + " | ".join(vals) + f" | {_f(r['f1']):.3f} |")
    (tdir / "per_cluster_recall.md").write_text("\n".join(md2) + "\n", encoding="utf-8")
    print(f"tables -> {tdir}")


# ------------------------------------------------------------------ figures
LABEL = {"AB": "AntiBenford (AB)", "AB-thm2": "AB + đk Định lý 2", "B-only": "Benford-only", "D-only": "Density-only"}
STYLE = {"AB-thm2": {"linestyle": "--", "hatch": "////"}}  # AB-thm2 shares AB's hue
COLOR = {"AB": "#257de0", "AB-thm2": "#257de0", "B-only": "#f47230", "D-only": "#00b894"}
GREY_REF, GREY_WHOLE, TEXT, TEXT2, GRID = "#666666", "#c8c8c8", "#191919", "#666666", "#e6e6e6"


def _digit_panel(plt, ax, counts, title):
    import matplotlib.ticker as mticker
    x = np.arange(1, 10)
    series = ["Whole graph"] + [s for s in STUDY_METHODS if s != "AB-thm2"]
    width = 0.8 / len(series)
    for i, s in enumerate(series):
        c = counts.get(s)
        if c is None or c.sum() == 0:
            continue
        lab = ("Whole graph" if s == "Whole graph" else LABEL[s]) + f" (n={int(c.sum())})"
        ax.bar(x + (i - (len(series) - 1) / 2) * width, c / c.sum(), width,
               color=GREY_WHOLE if s == "Whole graph" else COLOR[s], edgecolor="white", linewidth=0.8,
               label=lab, zorder=2)
    ax.plot(x, BENFORD, color=GREY_REF, marker="o", markersize=4, linewidth=1.5, linestyle="--",
            label="Benford (lý thuyết)", zorder=3)
    ax.set_xticks(x)
    ax.set_xlabel("Chữ số đầu")
    ax.set_ylim(0, 1.05)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(1.0, decimals=0))
    ax.grid(axis="y", color=GRID, zorder=0)
    ax.set_title(title, loc="left")
    ax.legend(fontsize=7.5, loc="upper right")


def make_figures(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.size": 10, "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT, "xtick.color": TEXT2,
        "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlesize": 11, "axes.titleweight": "bold", "legend.frameon": False, "figure.dpi": 150,
    })
    fdir = out / "figures"
    fdir.mkdir(parents=True, exist_ok=True)
    rows = _read_csv(out / "raw_runs.csv")
    digits = {}
    for r in _read_csv(out / "digit_counts.csv"):
        digits.setdefault(r["dataset"], {})[r["series"]] = np.array([int(r[str(d)]) for d in range(1, 10)])

    # 1) first-digit histograms: one per dataset + a 1x3 grid
    for ds in digits:
        fig, ax = plt.subplots(figsize=(7, 3.6))
        _digit_panel(plt, ax, digits[ds], f"{SHORT.get(ds, ds)} — phân phối chữ số đầu (cạnh trong tập bị cảnh báo)")
        ax.set_ylabel("Tỉ lệ cạnh")
        fig.tight_layout()
        fig.savefig(fdir / f"digit_hist_{ds}.png")
        plt.close(fig)
    grid = [d for d in ("synthetic_size80", "fixed_price_test", "fixed_price_chain_test") if d in digits]
    if grid:
        fig, axes = plt.subplots(1, len(grid), figsize=(5.2 * len(grid), 3.8), sharey=True)
        for ax, ds in zip(np.atleast_1d(axes), grid):
            _digit_panel(plt, ax, digits[ds], SHORT[ds])
        np.atleast_1d(axes)[0].set_ylabel("Tỉ lệ cạnh")
        fig.suptitle("Phân phối chữ số đầu 1–9: toàn đồ thị vs tập nút mỗi phương pháp chọn (raw)",
                     x=0.01, ha="left", fontweight="bold")
        fig.tight_layout()
        fig.savefig(fdir / "digit_hist_grid.png")
        plt.close(fig)

    have = {r["dataset"] for r in rows}

    # 2) F1 vs anomaly size
    syn = [d for d in SYN if d in have]
    if syn:
        sizes = [int(d.split("size")[1]) for d in syn]
        fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
        for ax, mode in zip(axes, STUDY_MODES):
            done = set()
            for meth in STUDY_METHODS:
                if meth == "AB-thm2" and mode == "raw":
                    continue
                ys = [_f(next(r["f1"] for r in rows if r["dataset"] == d and r["method"] == meth and r["mode"] == mode))
                      for d in syn]
                ax.plot(sizes, ys, color=COLOR[meth], marker="o" if meth != "AB-thm2" else "s", markersize=6,
                        linewidth=2, linestyle=STYLE.get(meth, {}).get("linestyle", "-"), label=LABEL[meth], zorder=3)
                if round(ys[-1], 2) not in done:
                    done.add(round(ys[-1], 2))
                    ax.annotate(f"{ys[-1]:.2f}", (sizes[-1], ys[-1]), xytext=(6, 0), textcoords="offset points",
                                va="center", fontsize=8, color=TEXT)
            ax.set_xticks(sizes)
            ax.set_xlabel("Kích thước mỗi cụm bất thường")
            ax.set_ylim(-0.02, 1.05)
            ax.grid(axis="y", color=GRID, zorder=0)
            ax.set_title(f"F1 trên Synthetic — {mode}", loc="left")
        axes[0].set_ylabel("F1 (mức nút)")
        h, lab = axes[1].get_legend_handles_labels()
        fig.legend(h, lab, loc="lower center", ncol=4, fontsize=8.5)
        fig.tight_layout(rect=(0, 0.08, 1, 1))
        fig.savefig(fdir / "f1_vs_size.png")
        plt.close(fig)

    # 3) negative tests: alerted nodes (0 = pass)
    neg = [d for d in NEG if d in have]
    if neg:
        fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
        x = np.arange(len(neg))
        w = 0.2
        for ax, mode in zip(axes, STUDY_MODES):
            for i, meth in enumerate(STUDY_METHODS):
                vals = [int(next(r["alerts"] for r in rows if r["dataset"] == d and r["method"] == meth and r["mode"] == mode))
                        for d in neg]
                bars = ax.bar(x + (i - 1.5) * w, vals, w, color=COLOR[meth], edgecolor="white", linewidth=0.8,
                              hatch=STYLE.get(meth, {}).get("hatch"), label=LABEL[meth], zorder=2)
                for b, v in zip(bars, vals):
                    ax.annotate("0 ✔" if v == 0 else str(v), (b.get_x() + b.get_width() / 2, v),
                                xytext=(0, 2), textcoords="offset points", ha="center", fontsize=8, color=TEXT)
            ax.set_xticks(x, [SHORT[d] for d in neg])
            ax.grid(axis="y", color=GRID, zorder=0)
            ax.set_title(f"Negative test — số nút bị cảnh báo ({mode})", loc="left")
        axes[0].set_ylabel("Số nút cảnh báo (0 = đạt)")
        axes[0].legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(fdir / "negative_alerts.png")
        plt.close(fig)

    # 4) psi(S) vs density for every raw block (Corollary 1 line)
    if have & set(SYN + NEG):
        fig, ax = plt.subplots(figsize=(6.6, 4.8))
        allv = []
        for meth in [x for x in STUDY_METHODS if x != "AB-thm2"]:
            for marker, group, glabel in (("o", SYN, "Synthetic"), ("^", NEG, "Negative")):
                xs, ys = [], []
                for ds in group:
                    p = out / meth / "raw" / ds / "metrics.json"
                    if p.exists():
                        for sg in json.loads(p.read_text(encoding="utf-8"))["subgraphs"]:
                            if sg["edges"] > 0 and sg["psi"] > 0:
                                xs.append(sg["density"])
                                ys.append(sg["psi"])
                if xs:
                    allv += xs + ys
                    ax.scatter(xs, ys, s=42, marker=marker, color=COLOR[meth], edgecolor="white", linewidth=1,
                               label=f"{LABEL[meth]} · {glabel}", zorder=3)
        if allv:
            lo, hi = min(allv) * 0.5, max(allv) * 2
            ax.plot([lo, hi], [lo, hi], color=GREY_REF, linestyle="--", linewidth=1.2, zorder=2)
            ax.annotate("ψ(S) = e(S)/|S|\n(Hệ quả 1)", (lo * 3, lo * 3), xytext=(10, -4), textcoords="offset points",
                        ha="left", va="top", fontsize=8, color=TEXT2)
            ax.set_xscale("log")
            ax.set_yscale("log")
        ax.set_xlabel("Mật độ e(S)/|S|")
        ax.set_ylabel("ψ(S) = χ²(S)/|S|")
        ax.set_title("ψ(S) theo mật độ — mỗi điểm 1 đồ thị con (raw)", loc="left")
        ax.text(0.99, 0.02, "Trên đường nét đứt = đáng ngờ theo Hệ quả 1", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=8, color=TEXT2)
        ax.grid(color=GRID, zorder=0)
        ax.legend(fontsize=7, loc="upper left")
        fig.tight_layout()
        fig.savefig(fdir / "psi_vs_density.png")
        plt.close(fig)
    print(f"figures -> {fdir}")


def run_study(args):
    out = args.output_root / ("ablation_study_simple" if args.simple else "ablation_study")
    evaluator = _load_evaluator()
    rows, digit_rows = [], []
    paths = resolve_inputs(args.inputs)
    for path in paths:
        study_dataset(path, args, out, evaluator, rows, digit_rows)
    done = {p.stem for p in paths}
    _merge_csv(out / "raw_runs.csv", rows, done)
    _merge_csv(out / "digit_counts.csv", digit_rows, done)
    make_tables(out)
    if not args.no_figures:
        make_figures(out)


def main():
    ap = base_parser(__doc__.splitlines()[0])
    ap.add_argument("--method", choices=METHODS + ("both",), default="both",
                    help="which ablation to run (default both)")
    ap.add_argument("--alpha", type=float, default=0.05,
                    help="benford_only: family-wise level, node alerted if p < alpha / n (default 0.05)")
    ap.add_argument("--min-density-ratio", type=float, default=0.0,
                    help="density_only: keep a block only if e(S)/|S| >= this x e(V)/|V| "
                         "(default 0 = report every block, like the other baselines)")
    ap.add_argument("--study", action="store_true",
                    help="run the ablation study instead: AB, AB-thm2, B-only, D-only x raw/thresholded, "
                         "scored with evaluate.py, plus tables and figures (see the ABLATION STUDY block)")
    ap.add_argument("--simple", action="store_true",
                    help="--study: peel on one edge per account pair instead of one per transaction")
    ap.add_argument("--no-figures", action="store_true", help="--study: skip the figures")
    args = ap.parse_args()
    if args.study:
        run_study(args)
        return
    for method in METHODS if args.method == "both" else (args.method,):
        run_all(method, args, DETECT[method])


if __name__ == "__main__":
    main()
