"""Fraudar baseline (Hooi et al., KDD 2016) on the AntiBenford benchmark.

Credit, code source, patches and removed functions: see README.md in this folder.

Pipeline, as in the original run_greedy.py / detectMultiple:
  * binary source x target adjacency matrix (Fraudar is unweighted; the
    transaction amount is ignored, repeated transactions collapse to 1),
  * logWeightedAveDegree (column weights 1/log(deg+5), the paper's default),
  * detectMultiple: after each block, its internal edges are zeroed and the
    greedy is run again. A node found again in a later block keeps its
    first rank.

Usage (from repo root):
  python AntiBenford_Data_Handoff_v2/methods/run_fraudar.py               # 6 benchmark sets
  python AntiBenford_Data_Handoff_v2/methods/run_fraudar.py data/ethereum_clean.csv
"""
from _common import BipartiteView, base_parser, run_all


# ============================================================================
# ORIGINAL: FRAUDAR v1.1 by Bryan Hooi et al. -- MinTree.py
# ============================================================================
# A tree data structure which stores a list of degrees and can quickly retrieve the min degree element,
# or modify any of the degrees, each in logarithmic time. It works by creating a binary tree with the 
# given elements in the leaves, where each internal node stores the min of its two children. 
import math
class MinTree:
    def __init__(self, degrees):
        self.height = int(math.ceil(math.log(len(degrees), 2)))
        self.numLeaves = 2 ** self.height
        self.numBranches = self.numLeaves - 1
        self.n = self.numBranches + self.numLeaves
        self.nodes = [float('inf')] * self.n
        for i in range(len(degrees)):
            self.nodes[self.numBranches + i] = degrees[i]
        for i in reversed(range(self.numBranches)):
            self.nodes[i] = min(self.nodes[2 * i + 1], self.nodes[2 * i + 2])

    # @profile
    def getMin(self):
        cur = 0
        for i in range(self.height):
            cur = (2 * cur + 1) if self.nodes[2 * cur + 1] <= self.nodes[2 * cur + 2] else (2 * cur + 2)
        # print "found min at %d: %d" % (cur, self.nodes[cur])
        return (cur - self.numBranches, self.nodes[cur])

    # @profile
    def changeVal(self, idx, delta):
        cur = self.numBranches + idx
        self.nodes[cur] += delta
        for i in range(self.height):
            cur = (cur - 1) // 2
            nextParent = min(self.nodes[2 * cur + 1], self.nodes[2 * cur + 2])
            if self.nodes[cur] == nextParent:
                break
            self.nodes[cur] = nextParent

    # [REMOVED: never called here] def dump

# ============================================================================
# ORIGINAL: FRAUDAR v1.1 by Bryan Hooi et al. -- greedy.py
# ============================================================================
# contains functions that run the greedy detector for dense regions in a sparse matrix. 
# use aveDegree or sqrtWeightedAveDegree or logWeightedAveDegree on a sparse matrix, 
# which returns ((rowSet, colSet), score) for the most suspicious block.

# [PATCH py3] `from __future__ import division` removed (default in Python 3)
import sys  # [PATCH py3]
import time
import math
import numpy as np
import random
from scipy import sparse
# [PATCH inline] `from MinTree import MinTree` -> class MinTree defined above
np.set_printoptions(threshold=sys.maxsize)  # [PATCH py3] was threshold='nan'
np.set_printoptions(linewidth=160)

# [REMOVED: never called here] def listToSparseMatrix

# [REMOVED: never called here] def readData
    

def detectMultiple(M, detectFunc, numToDetect):
    Mcur = M.copy().tolil()
    res = []
    for i in range(numToDetect):
        ((rowSet, colSet), score) = detectFunc(Mcur)
        res.append(((rowSet, colSet), score))
        (rs, cs) = Mcur.nonzero()
        for i in range(len(rs)):
            if rs[i] in rowSet and cs[i] in colSet:
                Mcur[rs[i], cs[i]] = 0 
    return res

# [REMOVED: never called here] def injectCliqueCamo

# sum of weighted edges in rowSet and colSet, plus node suspiciousness values, in matrix M
def c2Score(M, rowSet, colSet, nodeSusp):
    suspTotal = nodeSusp[0][list(rowSet)].sum() + nodeSusp[1][list(colSet)].sum()
    return M[list(rowSet),:][:,list(colSet)].sum(axis=None) + suspTotal


# [REMOVED: never called here] def jaccard

# [REMOVED: never called here] def getPrecision

# [REMOVED: never called here] def getRecall

# [REMOVED: never called here] def getFMeasure

# [REMOVED: never called here] def getRowPrecision

# [REMOVED: never called here] def getRowRecall

# [REMOVED: never called here] def getRowFMeasure

# [REMOVED: never called here] def sqrtWeightedAveDegree

# run greedy algorithm using logarithmic weights
def logWeightedAveDegree(M, nodeSusp=None):
    (m, n) = M.shape
    colSums = M.sum(axis=0)
    colWeights = np.squeeze(np.array(1.0 / np.log(np.squeeze(colSums) + 5)))
    colDiag = sparse.lil_matrix((n, n))
    colDiag.setdiag(colWeights)
    W = M * colDiag
    print("finished computing weight matrix")
    return fastGreedyDecreasing(W, colWeights, nodeSusp)

def aveDegree(M, nodeSusp=None):
    (m, n) = M.shape
    return fastGreedyDecreasing(M, [1] * n, nodeSusp)

# [REMOVED: never called here] def subsetAboveDegree

# @profile
def fastGreedyDecreasing(M, colWeights, nodeSusp=None):
    (m, n) = M.shape
    if nodeSusp is None:
        nodeSusp = (np.zeros(m), np.zeros(n))
    Md = M.todok()
    Ml = M.tolil()
    Mlt = M.transpose().tolil()
    rowSet = set(range(0, m))
    colSet = set(range(0, n))
    curScore = c2Score(M, rowSet, colSet, nodeSusp)

    bestAveScore = curScore / (len(rowSet) + len(colSet))
    bestSets = (rowSet, colSet)
    print("finished initialization")
    rowDeltas = np.squeeze(M.sum(axis=1).A) + nodeSusp[0] # contribution of this row to total weight, i.e. *decrease* in total weight when *removing* this row
    colDeltas = np.squeeze(M.sum(axis=0).A) + nodeSusp[1]
    print("finished setting deltas")
    rowTree = MinTree(rowDeltas)
    colTree = MinTree(colDeltas)
    print("finished building min trees")

    numDeleted = 0
    deleted = []
    bestNumDeleted = 0

    while rowSet and colSet:
        if (len(colSet) + len(rowSet)) % 100000 == 0:
            print("current set size = %d" % (len(colSet) + len(rowSet),))
        (nextRow, rowDelt) = rowTree.getMin()
        (nextCol, colDelt) = colTree.getMin()
        if rowDelt <= colDelt:
            curScore -= rowDelt
            for j in Ml.rows[nextRow]:
                delt = colWeights[j]
                colTree.changeVal(j, -colWeights[j])
            rowSet -= {nextRow}
            rowTree.changeVal(nextRow, float('inf'))
            deleted.append((0, nextRow))
        else:
            curScore -= colDelt
            for i in Mlt.rows[nextCol]:
                delt = colWeights[nextCol]
                rowTree.changeVal(i, -colWeights[nextCol])
            colSet -= {nextCol}
            colTree.changeVal(nextCol, float('inf'))
            deleted.append((1, nextCol))

        numDeleted += 1
        curAveScore = curScore / (len(colSet) + len(rowSet))

        if curAveScore > bestAveScore:
            bestAveScore = curAveScore
            bestNumDeleted = numDeleted

    # reconstruct the best row and column sets
    finalRowSet = set(range(m))
    finalColSet = set(range(n))
    for i in range(bestNumDeleted):
        if deleted[i][0] == 0: 
            finalRowSet.remove(deleted[i][1])
        else:
            finalColSet.remove(deleted[i][1])
    return ((finalRowSet, finalColSet), bestAveScore)

# ============================================================================
# RUNNER (benchmark I/O only, no algorithm logic)
# ============================================================================
WEIGHTINGS = {"log": logWeightedAveDegree, "ave": aveDegree}


def detect(src, dst, amt, args):
    view = BipartiteView(src, dst, binary=True)
    M = view.matrix.tocsc()
    results = detectMultiple(M, WEIGHTINGS[args.weighting], args.blocks)
    blocks = []
    for (row_set, col_set), score in results:
        blocks.append({
            "nodes": view.nodes(sorted(row_set), sorted(col_set)),
            "score": float(score),
            "n_rows": len(row_set),
            "n_cols": len(col_set),
        })
    params = {
        "weighting": args.weighting,
        "blocks": args.blocks,
        "matrix_shape": list(M.shape),
        "nnz": int(M.nnz),
        "source": "FRAUDAR v1.1, Bryan Hooi (camo.zip)",
    }
    return blocks, params


def main():
    ap = base_parser(__doc__.splitlines()[0])
    ap.add_argument("--weighting", choices=sorted(WEIGHTINGS), default="log",
                    help="log = logWeightedAveDegree (default), ave = unweighted aveDegree")
    args = ap.parse_args()
    run_all("fraudar", args, detect)


if __name__ == "__main__":
    main()
