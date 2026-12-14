"""EigenSpokes baseline (Prakash et al., PAKDD 2010) on the AntiBenford benchmark.

Credit, code source, patches and removed functions: see README.md in this folder.

Code: spartan2 release 0.1.3-post4 (c9e48a8, 2021-12-20),
spartan/model/eigenspokes/EigenSpokes.py (last changed 32bc716, 2020-08-10).
It was replaced on 2022-04-23 (e3ac9bb); that version is not used.

Setup:
  * source x target matrix, entries = number of transactions on that pair,
  * one call run(k=--num-sing, spartan2 default 10): take the k-th and (k-1)-th
    left singular vectors and flag rows (source nodes) whose value lies outside
    the band +-1/sqrt(n_col+1) in either vector. Only source nodes are returned.

Usage (from repo root):
  python AntiBenford_Data_Handoff_v2/methods/run_eigenspokes.py
"""
from _common import BipartiteView, base_parser, run_all


# ============================================================================
# ORIGINAL: spartan2 release 0.1.3-post4 (c9e48a8) spartan/model/_model.py (Model, DMmodel)
# ============================================================================
class Model():
    '''Basic class of model entity.

    Attributes
    ----------
    model_name : str
        name of model
    '''


class DMmodel(Model):
    '''Interface for data mining model.
    '''

# ============================================================================
# ORIGINAL: spartan2 release 0.1.3-post4 (c9e48a8) spartan/model/eigenspokes/EigenSpokes.py (last changed 32bc716, 2020-08-10)
# ============================================================================
import numpy as np
# [PATCH inline] `from .._model import DMmodel` -> class defined above
import scipy.sparse.linalg as slin
import numpy as np
from scipy.sparse import csc_matrix, coo_matrix, csr_matrix, lil_matrix


class EigenSpokes(DMmodel):
    def __init__(self, data_mat):
        self.data = data_mat

    def run(self, k = 10):
        sparse_matrix = self.data.to_scipy()
        sparse_matrix = sparse_matrix.asfptype()
        RU, RS, RVt = slin.svds(sparse_matrix, k)
        RV = np.transpose(RVt)
        U, S, V = np.flip(RU, axis=1), np.flip(RS), np.flip(RV, axis=1)

        n_row = U.shape[0]
        n_col = V.shape[0]

        x_lower_bound = -1 / np.sqrt(n_col + 1)
        y_lower_bound = -1 / np.sqrt(n_col + 1)
        x_upper_bound = 1 / np.sqrt(n_col + 1)
        y_upper_bound = 1 / np.sqrt(n_col + 1)

        real_index1 = S.shape[0] - 1
        real_index2 = S.shape[0] - 2

        x = U[:, real_index1]
        y = U[:, real_index2]
    

        list_x_lower_outliers = [index for index in range(len(x)) if x[index] > x_lower_bound]
        list_y_lower_outliers = [index for index in range(len(y)) if y[index] > y_lower_bound]
        list_x_upper_outliers = [index for index in range(len(x)) if x[index] < x_upper_bound]
        list_y_upper_outliers = [index for index in range(len(y)) if y[index] < y_upper_bound]

        outliers_index = list(set(list_x_lower_outliers) & set(list_y_lower_outliers) &
                              set(list_x_upper_outliers) & set(list_y_upper_outliers))
        inliers_index = list(set(range(len(x))).difference(outliers_index))

        outliers_index, inliers_index = inliers_index, outliers_index
        print("Outliters:")
        print(outliers_index)
        return outliers_index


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
    M = view.matrix.tocsr()
    rows = EigenSpokes(_TensorAdapter(M)).run(k=args.num_sing)  # row (source-node) indices
    blocks = [{"nodes": view.nodes(rows, []), "score": 1, "n_rows": len(rows), "n_cols": 0}]
    params = {
        "num_sing": args.num_sing,
        "matrix_shape": list(M.shape), "nnz": int(M.nnz),
        "source": "spartan2 release 0.1.3-post4 (c9e48a8) spartan/model/eigenspokes (BGT-M)",
    }
    return blocks, params


def main():
    ap = base_parser(__doc__.splitlines()[0])
    ap.add_argument("--num-sing", type=int, default=10,
                    help="run(k=...): number of singular vectors (spartan2 default 10)")
    args = ap.parse_args()
    run_all("eigenspokes", args, detect)


if __name__ == "__main__":
    main()
