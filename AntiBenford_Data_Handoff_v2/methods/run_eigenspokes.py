"""EigenSpokes baseline (Prakash et al., PAKDD 2010) on the AntiBenford benchmark.

Credit, code source, patches and removed functions: see README.md in this folder.

Setup:
  * source x target matrix, entries = number of transactions on that pair,
  * spoke k (k = 0..blocks-1) = rows whose k-th left singular vector entry
    exceeds 1/sqrt(m), plus columns whose k-th right singular vector entry
    exceeds 1/sqrt(n) (is_directed=True keeps both sides).

Usage (from repo root):
  python AntiBenford_Data_Handoff_v2/methods/run_eigenspokes.py
"""
from _common import BipartiteView, base_parser, run_all


# ============================================================================
# ORIGINAL: spartan2 spartan/model/_model.py (Model, DMmodel)
# ============================================================================
class Model():
    '''Basic class of model entity.

    Attributes
    ----------
    model_name : str
        name of model
    '''

    # [REMOVED: never called here] def __init__

    # [REMOVED: never called here] def __create__


class DMmodel(Model):
    '''Interface for data mining model.
    '''

    # [REMOVED: never called here] def __init__

    # [REMOVED: never called here] def __create__

    # [REMOVED: never called here] def run

# ============================================================================
# ORIGINAL: spartan2 spartan/model/eigenspokes/EigenSpokes.py
# ============================================================================
import numpy as np
# [PATCH inline] `from .._model import DMmodel` -> class defined above
import scipy.sparse.linalg as slin
import numpy as np
from scipy.sparse import csc_matrix, coo_matrix, csr_matrix, lil_matrix


class EigenSpokes(DMmodel):
    def __init__(self, data_mat):
        self.data = data_mat

    def run(self, k = 0, is_directed = False):
        sparse_matrix = self.data.to_scipy()
        sparse_matrix = sparse_matrix.asfptype()
        RU, RS, RVt = slin.svds(sparse_matrix, k+3)
        RV = np.transpose(RVt)
        U, S, V = np.flip(RU, axis=1), np.flip(RS), np.flip(RV, axis=1)

        m = U.shape[0]
        n = V.shape[0]

        x = U[:, k] * -1 if np.abs(np.min(U[:, k])) > np.abs(np.max(U[:, k])) else U[:, k]  # [PATCH] was U[k] (a row, not the k-th singular vector)
        y = V[:, k] * -1 if np.abs(np.min(V[:, k])) > np.abs(np.max(V[:, k])) else V[:, k]  # [PATCH] was V[k]

        x_outliers = [index for index in range(len(x)) if x[index] > 1 / np.sqrt(m)]
        y_outliers = [index for index in range(len(y)) if y[index] > 1 / np.sqrt(n)]
 
        if is_directed:
            return (x_outliers, y_outliers)
        else:
            return x_outliers
    
    
    # [REMOVED: never called here] def anomaly_detection

    # [REMOVED: never called here] def save

# ============================================================================
# RUNNER (benchmark I/O only, no algorithm logic)
# ============================================================================
class _TensorAdapter:
    """The subset of spartan.STensor that EigenSpokes.run() touches."""

    def __init__(self, sm):
        self.sm = sm

    def to_scipy(self):
        return self.sm


def detect(src, dst, amt, args):
    view = BipartiteView(src, dst, binary=False)
    model = EigenSpokes(_TensorAdapter(view.matrix.tocsr()))
    blocks = []
    for k in range(args.blocks):
        rows, cols = model.run(k=k, is_directed=True)
        blocks.append({
            "nodes": view.nodes(rows, cols),
            "score": k + 1,  # spoke index; EigenSpokes has no block score
            "n_rows": len(rows),
            "n_cols": len(cols),
        })
    params = {
        "blocks": args.blocks, "is_directed": True,
        "matrix_shape": list(view.matrix.shape), "nnz": int(view.matrix.nnz),
        "source": "spartan2 spartan/model/eigenspokes (BGT-M), U[:,k] fix",
    }
    return blocks, params


def main():
    args = base_parser(__doc__.splitlines()[0]).parse_args()
    run_all("eigenspokes", args, detect)


if __name__ == "__main__":
    main()
