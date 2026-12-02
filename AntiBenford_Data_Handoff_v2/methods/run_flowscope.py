"""FlowScope baseline (Li et al., AAAI 2020) on the AntiBenford benchmark.

Credit, code source, patches and removed functions: see README.md in this folder.

Setup, following the official spartan2 FlowScope tutorial:
  * edges weighted by money: entry (u, v) = total amount u sent to v,
  * a 3-partite chain A -> M -> C; with a single transaction network both
    layers are the same N x N matrix over one account index, so any account
    can be a source, a middle (pass-through) account or a destination,
  * run(k, level=0, alpha=4, maxsize=-1) -- tutorial defaults; after each block
    all edges touching its nodes are removed (del_block).
  * block nodes = A u M u C, mapped back to account IDs.

Usage (from repo root):
  python AntiBenford_Data_Handoff_v2/methods/run_flowscope.py data/ethereum_clean.csv
"""
from _common import NodeView, base_parser, run_all


# ============================================================================
# ORIGINAL: spartan2 spartan/model/flowscope/mytools/MinTree.py
# ============================================================================
# A tree data structure which stores a list of degrees and can quickly retrieve the min degree element,
# or modify any of the degrees, each in logarithmic time. It works by creating a binary tree with the
# given elements in the leaves, where each internal node stores the min of its two children.
# min tree, which can fetch min value quickly
import math
import numpy as np
class MinTree:
    def __init__(self, degrees):
        degrees = self.checktype(degrees)
        self.height = int(math.ceil(math.log(len(degrees), 2)))
        self.numLeaves = 2 ** self.height  #  the operater form of pow
        self.numBranches = self.numLeaves - 1
        self.n = self.numBranches + self.numLeaves
        self.nodes = [float('inf')] * self.n
        for i in range(len(degrees)):
            self.nodes[self.numBranches + i] = degrees[i]
        for i in reversed(range(self.numBranches)):
            self.nodes[i] = min(self.nodes[2 * i + 1], self.nodes[2 * i + 2])

    def getMin(self):
        cur = 0
        for i in range(self.height):
            cur = (2 * cur + 1) if self.nodes[2 * cur + 1] <= self.nodes[2 * cur + 2] else (2 * cur + 2)  #  select one from left child and right child
        return (cur - self.numBranches, self.nodes[cur])

    # [REMOVED: never called here] def index_of

    # return the renewed value of degrees[idx]
    def changeVal(self, idx, delta):
        idx = self.checktype(idx)
        delta = self.checktype(delta)
        cur = self.numBranches + idx
        if self.nodes[cur] == float('inf'):
            return float('inf')

        self.nodes[cur] = self.nodes[cur] + delta

        for i in range(self.height):
            cur = (cur - 1) // 2
            nextParent = min(self.nodes[2 * cur + 1], self.nodes[2 * cur + 2])
            if self.nodes[cur] == nextParent:
                break
            self.nodes[cur] = nextParent
        return self.nodes[cur]

    # return the renewed value of degrees[idx]
    def setVal (self, idx, new_value):
        idx = self.checktype(idx)
        new_value = self.checktype(new_value)
        cur = self.numBranches + idx
        if self.nodes[cur] == float('inf'):
            return float('inf')

        self.nodes[cur] = new_value
        for i in range(self.height):
            cur = (cur - 1) // 2
            nextParent = min(self.nodes[2 * cur + 1], self.nodes[2 * cur + 2])
            if self.nodes[cur] == nextParent:
                break
            self.nodes[cur] = nextParent
        return self.nodes[cur]

    # [REMOVED: never called here] def dump

    def checktype(self, obj):
        obj_type = type(obj)
        if obj_type is np.ndarray:
            obj = obj.tolist()
            return obj
        elif isinstance(obj, list):
            obj = (np.array(obj)).tolist()
            return obj
        elif np.issubdtype(obj_type, np.integer):
            obj = int(obj)
            return obj
        elif np.issubdtype(obj_type, np.floating):
            obj = float(obj)
            return obj
        elif isinstance(obj, int):
            return obj
        elif isinstance(obj, float):
            return obj
        else: raise Exception('The type of ', obj,' is the wrong type! Type is', type(obj))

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
# ORIGINAL: spartan2 spartan/model/flowscope/flowscopeFraudDect.py
# ============================================================================
import sys, os, time
import numpy as np
# [PATCH inline] `from .mytools.MinTree import MinTree` -> class MinTree defined above

# [PATCH inline] `from .._model import DMmodel` -> class defined above
# [REMOVED import] `from ...util.basicutil import param_default`: imported but never used
# [REMOVED import] `from ...backend import STensor`: imported but never used

def del_block(M, rowSet ,colSet):
    M = M.tolil()

    (rs, cs) = M.nonzero()
    for i in range(len(rs)):
        if rs[i] in rowSet or cs[i] in colSet:
            M[rs[i], cs[i]] = 0
    return M.tolil()


class FlowScope( DMmodel ):
    '''Anomaly detection base on contrastively dense subgraphs, considering
    topological, temporal, and categorical (e.g. rating scores) signals, or
    any supported combinations.

    Parameters
    ----------
    graph: Graph
        Graph instance contains adjency matrix, and possible multiple signals.
    '''
    def __init__(self, graphList: list):
        self.graphnum = len(graphList)
        self.graphlist = graphList
                    

    # [REMOVED: never called here] def __str__

    
    def run(self,  k=3, level=0, alpha=4, maxsize=-1):
        
        print("you are running with ", self.graphnum+1," partite graph")
        self.nres = []
        self.level = level
        self.alpha = alpha
        self.k = k
        self.maxsize = maxsize
        
        isCorrectInput = self.checkinput()
        if not isCorrectInput:
            print('wrong input: exit')
        else:
            self.initData()
            for i in range(self.k):
                if self.level == 0:
                    (finalsets, score) = self.fastGreedyDecreasing()
                else:
                    return print("No such level know")
    
                self.nres.append([finalsets, score])
    
                for j in range(len(self.mcurlist)):
                    self.mcurlist[j] = del_block(self.mcurlist[j], finalsets[j], finalsets[j+1])
                    self.mtranslist[j] = del_block(self.mtranslist[j], finalsets[j+1], finalsets[j])
        return self.nres
    
    
    def checkinput(self):
        isCorrectInput = True
        if not isinstance(self.maxsize, int) and not isinstance(self.maxsize,tuple):
            print('block size limit must be an integer or a tuple')
            isCorrectInput = False
        elif isinstance(self.maxsize, int):
            if self.maxsize >= 0 and self.maxsize < self.graphnum + 1:
                print('block size must be larger than the number of dimensions of multipartite graph')
                isCorrectInput = False
            if self.maxsize < 0 and self.maxsize != -1:
                print('negatives except -1 are wrong input (-1 means no size limit)')
                isCorrectInput = False
        elif isinstance(self.maxsize, tuple):
            if len(self.maxsize) != self.graphnum + 1:
                print('please enter the node size limit for each dimension of multipartite graph')
                isCorrectInput = False
            else:
                for mode in range(len(self.maxsize)):
                    if not isinstance(self.maxsize[mode], int):
                        print('The node size limit of each dimension must be an integer(-1 for no limit)')
                        isCorrectInput = False
                    if self.maxsize[mode] <= 0 and self.maxsize[mode] != -1:
                        print('node size of any dimension should be -1 or any positive integer')
                        isCorrectInput = False
        return isCorrectInput

    def initData(self):
        self.mcurlist = []
        self.mtranslist = []
        for i in range(len(self.graphlist)):
            self.mcurlist.append(self.graphlist[i].graph_tensor._data.copy().tocsr().tolil().astype(np.float64))
            self.mtranslist.append(self.graphlist[i].graph_tensor._data.copy().tocsr().tolil().transpose()) 
    
    
    def initGreedy(self):
        self.sets = []
        self.dtrees = []
        self.deltaslist = []
        self.curScorelist = []
        self.curAveScorelist = []

        self.sets.append(set(range(self.mcurlist[0].shape[0])))
        for i in range(len(self.mcurlist)-1):
            self.sets.append(set(range(self.mcurlist[i].shape[1])))
        self.sets.append(set(range(self.mcurlist[-1].shape[1])))

        s = 0
        for i in range(len(self.sets)):
            s += len(self.sets[i])
        
        rowDeltas = np.squeeze(self.mcurlist[0].sum(axis=1, dtype=np.float64).A)  # sum of A
        self.dtrees.append(MinTree(rowDeltas))
        for i in range(len(self.mcurlist)-1):
            midDeltas1 = np.squeeze(self.mcurlist[i].sum(axis=0, dtype=np.float64).A)
            midDeltas2 = np.squeeze(self.mcurlist[i+1].sum(axis=1, dtype=np.float64).A)
            self.deltaslist.append(midDeltas1)
            self.deltaslist.append(midDeltas2)
            
            mid_min = []
            mid_max = []
            for (m1, m2) in zip(midDeltas1, midDeltas2):
                temp = min(m1, m2)  # fi
                temp2 = max(m1, m2)  # qi
                mid_min.append(temp)
                mid_max.append(temp2)

            mid_min = np.array(mid_min)
            mid_max = np.array(mid_max)
            mid_priority = (1 + self.alpha) * mid_min - self.alpha * mid_max
            self.dtrees.append(MinTree(mid_priority))

            curScore1 = sum(mid_min)
            curScore2 = sum(abs(midDeltas1 - midDeltas2))
            self.curScorelist.append(curScore1)
            self.curScorelist.append(curScore2)
            curAveScore1 = curScore1 / s
            curAveScore2 = curScore2 / s
            self.curAveScorelist.append(curAveScore1)
            self.curAveScorelist.append(curAveScore2)

        colDeltas = np.squeeze(self.mcurlist[-1].sum(axis=0, dtype=np.float64).A)  # sum of C
        self.dtrees.append(MinTree(colDeltas))
        
        

    def updateConnNode(self, mold, index, mindelta):
        if mold == 0:
            # update  the  weight of connected nodes
            for j in self.mcurlist[0].rows[mindelta]:  # A
                
                if self.deltaslist[0][j] == -1:
                    continue
                new_md1 = self.deltaslist[0][j] - self.mcurlist[0][mindelta, j]
                tempmin = min(self.deltaslist[0][j], self.deltaslist[1][j])
                if (new_md1) < tempmin:  # if in-degree know is the smallist one, update the curScore1
                    self.curScorelist[0] -= (tempmin - new_md1)

                self.curScorelist[1] += abs(new_md1 - self.deltaslist[1][j]) - abs(self.deltaslist[0][j] - self.deltaslist[1][j])
                self.deltaslist[0][j] = new_md1

                # update mid_tree
                mid_delta_value = abs(self.deltaslist[0][j] - self.deltaslist[1][j])
                new_mid_w = min(self.deltaslist[0][j], self.deltaslist[1][j]) - self.alpha * mid_delta_value
                self.dtrees[1].setVal(j, new_mid_w)

            self.sets[0] -= {mindelta}  # update rowSet
            self.dtrees[0].changeVal(mindelta, float('inf'))
            self.deleted.append((index, mindelta)) 
            self.numDeleted += 1

        elif mold == 2:   # C
            # update mD1, mD2, and mid_tree
            for i in self.mtranslist[-1].rows[mindelta]:
                if self.deltaslist[-1][i] == -1:
                    continue

                new_md2 = self.deltaslist[-1][i] - self.mtranslist[-1][mindelta, i]
                tempmin = min(self.deltaslist[-1][i], self.deltaslist[-2][i])
                if (new_md2) < tempmin:
                    self.curScorelist[-2] -= (tempmin - new_md2)

                self.curScorelist[-1] += abs(new_md2 - self.deltaslist[-2][i]) - abs(self.deltaslist[-1][i] - self.deltaslist[-2][i])
                self.deltaslist[-1][i] = new_md2

                mid_delta_value = abs(self.deltaslist[-1][i] - self.deltaslist[-2][i])
                new_mid_w = min(self.deltaslist[-1][i], self.deltaslist[-2][i]) - self.alpha * mid_delta_value
                self.dtrees[-2].setVal(i, new_mid_w)

            self.sets[-1] -= {mindelta}
            self.dtrees[-1].changeVal(mindelta, float('inf'))
            self.deleted.append((index, mindelta))
            self.numDeleted += 1

        elif mold == 1:

            self.curScorelist[2 * index - 2] -= min(self.deltaslist[2 * index - 2][mindelta],
                                                    self.deltaslist[2 * index - 1][mindelta])
            self.curScorelist[2 * index - 1] -= abs(
                self.deltaslist[2 * index - 2][mindelta] - self.deltaslist[2 * index - 1][mindelta])

            self.deltaslist[2 * index - 2][mindelta] = -1
            self.deltaslist[2 * index - 1][mindelta] = -1

            for j in self.mcurlist[index].rows[mindelta]:
                if index < (len(self.dtrees) - 2):
                    if self.deltaslist[2 * index][j] == -1:
                        continue
                    new_md1 = self.deltaslist[2 * index][j] - self.mcurlist[index][mindelta, j]
                    tempmin = min(self.deltaslist[2 * index][j], self.deltaslist[2 * index + 1][j])
                    if (new_md1) < tempmin:  # if in-degree know is the smallist one, update the curScore1
                        self.curScorelist[2 * index] -= (tempmin - new_md1)

                    self.curScorelist[2 * index + 1] += abs(new_md1 - self.deltaslist[2 * index + 1][j]) - abs(
                        self.deltaslist[2 * index][j] - self.deltaslist[2 * index + 1][j])
                    self.deltaslist[2 * index][j] = new_md1


                    mid_delta_value = abs(self.deltaslist[2 * index][j] - self.deltaslist[2 * index + 1][j])
                    new_mid_w = min(self.deltaslist[2 * index][j], self.deltaslist[2 * index + 1][j]) - self.alpha * mid_delta_value
                    self.dtrees[index + 1].setVal(j, new_mid_w)
                else:
                    self.dtrees[index + 1].changeVal(j, -self.mcurlist[index][mindelta, j])

            for j in self.mtranslist[index - 1].rows[mindelta]:
                if index > 1:
                    if self.deltaslist[2 * index - 3][j] == -1:
                        continue

                    new_md2 = self.deltaslist[2 * index - 3][j] - self.mtranslist[index - 1][mindelta, j]
                    tempmin = min(self.deltaslist[2 * index - 3][j], self.deltaslist[2 * index - 4][j])
                    if (new_md2) < tempmin:
                        self.curScorelist[2 * index - 4] -= (tempmin - new_md2)

                    self.curScorelist[2 * index - 3] += abs(new_md2 - self.deltaslist[2 * index - 4][j]) - abs(
                        self.deltaslist[2 * index - 3][j] - self.deltaslist[2 * index - 4][j])
                    self.deltaslist[2 * index - 3][j] = new_md2

                    mid_delta_value = abs(self.deltaslist[2 * index - 3][j] - self.deltaslist[2 * index - 4][j])
                    new_mid_w = min(self.deltaslist[2 * index - 3][j], self.deltaslist[2 * index - 4][j]) - self.alpha * mid_delta_value
                    self.dtrees[index - 1].setVal(j, new_mid_w)
                else:
                    self.dtrees[index - 1].changeVal(j, -self.mtranslist[index - 1][mindelta, j])

            self.sets[index] -= {mindelta}
            self.dtrees[index].changeVal(mindelta, float('inf'))
            self.deleted.append((index, mindelta))
            self.numDeleted += 1
            
    
    # find the smallest one in all set
    def findmin(self):
        resmin = []
        for i in range(len(self.dtrees)):
            (next, delt) = self.dtrees[i].getMin()
            resmin.append((next, delt))

        min1 = resmin[0][1] * (1 + self.alpha) 
        min2 = resmin[-1][1] * (1 + self.alpha)
        min_weight = min1
        minidx = resmin[0][0]
        idx = 0
        mold = 0
        
        if min2 < min_weight:
            min_weight = min2
            idx = len(resmin) - 1
            mold = 2
            minidx = resmin[-1][0]
        for i in range(len(resmin) - 2):
            if resmin[i + 1][1] < min_weight:
                min_weight = resmin[i + 1][1]
                minidx = resmin[i + 1][0]
                idx = i + 1
                mold = 1
        
        return mold, idx, minidx
        
        
    def checkset(self):
        res = True
        for i in range(len(self.sets)):
            res = self.sets[i] and res
        return res


    def checksize(self):
        isCorrectSize = True
        if isinstance(self.maxsize, tuple):
            for mode in range(len(self.maxsize)):
                if self.maxsize[mode] != -1 and len(self.sets[mode]) > self.maxsize[mode]:
                    isCorrectSize = False
                    break
        if isinstance(self.maxsize, int) and self.maxsize > 0:
            nodesum = sum([len(self.sets[mode]) for mode in range(len(self.sets))])
            if nodesum > self.maxsize:
                isCorrectSize = False
        return isCorrectSize
    
    # use to print the result of algorithm
    def printres(self):
        print('best delete number : ', self.bestNumDeleted)
        res1 = 'nodes number remaining:  '
        for i in range(len(self.sets)):
            res1 += str(len(self.sets[i])) + ' '
        print(res1)
        res2 = 'matrix mass remaining:  '
        for i in range(len(self.curScorelist)):
            res2 += str((self.curScorelist[i])) + ' '
        print(res2)

        print('best score of g(S): ', self.bestAveScore)
        res3 = 'min value of the tree :  '
        for i in range(len(self.dtrees)):
            res3 += str((self.dtrees[i].getMin())) + ' '
        print(res3)
  
    
        
    def fastGreedyDecreasing(self):
        print('this is the cpu version of FlowScope')  
        print('start  greedy')

        self.initGreedy()

        self.bestAveScore = float('-inf')

        self.numDeleted = 0
        self.deleted = []
        self.bestNumDeleted = 0

        curall = 0
        for i in range(0, len(self.curScorelist), 2):
            curall += self.curAveScorelist[i] - self.alpha * self.curAveScorelist[i+1]
        print('initial score of g(S):', curall)
        while self.checkset():  # repeat deleting until one node set in null

            mold, idx, minidx = self.findmin()

            self.updateConnNode(mold=mold, index=idx, mindelta=minidx)
            
            s = 0
            for i in range(len(self.sets)):
                s += len(self.sets[i])
            if (s) > 0:
                for i in range(0, len(self.curAveScorelist), 2):
                    self.curAveScorelist[i] = self.curScorelist[i] / s
                    self.curAveScorelist[i+1] = self.curScorelist[i+1] / s
            else:
                print("something wrong in FlowScope")
                for i in range(0, len(self.curAveScorelist), 2):
                    self.curAveScorelist[i] = 0
                    self.curAveScorelist[i+1] = 0
            isCorrectSize = self.checksize()
            if isCorrectSize:
                curAveScore = 0
                for i in range(0, len(self.curAveScorelist), 2):
                    curAveScore += self.curAveScorelist[i] - self.alpha * self.curAveScorelist[i + 1]
                if curAveScore >= self.bestAveScore:
                    self.bestNumDeleted = self.numDeleted
                    self.bestAveScore = curAveScore
                
        self.printres()

        finalsets = []
        finalsets.append(set(range(self.mcurlist[0].shape[0])))
        for i in range(len(self.mcurlist) - 1):
            finalsets.append(set(range(self.mcurlist[i].shape[1])))
        finalsets.append(set(range(self.mcurlist[-1].shape[1])))
        
        for i in range(self.bestNumDeleted):
            finalsets[self.deleted[i][0]].remove(self.deleted[i][1])
        
        res = 'the block size is: '
        for i in range(len(finalsets)):
            res += str(len(finalsets[i])) + ' '
        print(res+'\n')
        
        return finalsets, self.bestAveScore


    # [REMOVED: never called here] def anomaly_detection

# ============================================================================
# RUNNER (benchmark I/O only, no algorithm logic)
# ============================================================================
class _GraphAdapter:
    """The subset of spartan.Graph that FlowScope.initData() touches."""

    class _Tensor:
        def __init__(self, sm):
            self._data = sm

    def __init__(self, sm):
        self.graph_tensor = self._Tensor(sm)


def detect(src, dst, amt, args):
    view = NodeView(src, dst, amt)
    sm = view.matrix
    model = FlowScope([_GraphAdapter(sm), _GraphAdapter(sm)])
    nres = model.run(k=args.blocks, level=0, alpha=args.alpha, maxsize=args.maxsize)
    blocks = []
    for finalsets, score in nres:
        a, m, c = finalsets
        blocks.append({
            "nodes": view.nodes(a, m, c),
            "score": float(score),
            "n_sources": len(a), "n_middle": len(m), "n_destinations": len(c),
        })
    params = {
        "blocks": args.blocks, "level": 0, "alpha": args.alpha, "maxsize": args.maxsize,
        "layers": "same N x N amount-weighted matrix for A->M and M->C",
        "matrix_shape": list(sm.shape), "nnz": int(sm.nnz),
        "source": "spartan2 spartan/model/flowscope (BGT-M)",
    }
    return blocks, params


def main():
    ap = base_parser(__doc__.splitlines()[0])
    ap.add_argument("--alpha", type=float, default=4, help="lambda in the paper (default 4)")
    ap.add_argument("--maxsize", type=int, default=-1, help="block size limit, -1 = none (default)")
    args = ap.parse_args()
    run_all("flowscope", args, detect)


if __name__ == "__main__":
    main()
