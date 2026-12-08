# Baseline cho AntiBenford

Thư mục này chứa bốn phương pháp tìm subgraph dày dùng để so sánh với AntiBenford.

| File | Phương pháp | Paper so sánh trên |
|---|---|---|
| `run_eigenspokes.py` | EigenSpokes | Synthetic (Hình 2), runtime Ethereum (Hình 5b) |
| `run_Holoscope.py` | HoloScope | Synthetic (Hình 2), runtime Ethereum (Hình 5b) |
| `run_flowscope.py` | FlowScope | Ethereum (mục 4.3), runtime (Hình 5b) |
| `run_fraudar.py` | Fraudar | Không có trong paper |
| `run_ablations.py` | Benford-only, Density-only (ablation của AntiBenford) | Không có trong paper |
| `_common.py` | Đọc CSV, dựng ma trận, đo runtime, ghi kết quả | |

Mỗi file `run_*.py` chứa nguyên văn code thuật toán của tác giả trong các khối `# ORIGINAL: ...`. Khối `# RUNNER` ở cuối file chỉ đọc và ghi dữ liệu, không có logic thuật toán.

## Cách chạy

Chạy từ thư mục gốc của repo. Không truyền tham số thì chạy cả sáu bộ benchmark trong `data/`:

```bash
python AntiBenford_Data_Handoff_v2/methods/run_fraudar.py
python AntiBenford_Data_Handoff_v2/methods/run_Holoscope.py synthetic_size80
python AntiBenford_Data_Handoff_v2/methods/run_eigenspokes.py
python AntiBenford_Data_Handoff_v2/methods/run_flowscope.py data/ethereum_clean.csv
python AntiBenford_Data_Handoff_v2/methods/run_ablations.py                      # benford_only + density_only
python AntiBenford_Data_Handoff_v2/methods/run_ablations.py --method density_only data/ethereum_clean.csv
```

Mỗi bộ dữ liệu ghi ra `results/<method>/<dataset>/` ba file:

- `predictions.csv`: cột `rank,node_id,score`. Nút xuất hiện ở nhiều khối giữ thứ hạng đầu tiên.
- `run_info.json`: `runtime_sec`, tham số, kích thước từng khối.
- `algo.log`: những gì code gốc in ra. Thêm `--verbose` để in thẳng ra màn hình.

Tham số chung là `-k` (số khối, mặc định 3), `--output-root` và `--seed` (mặc định 0). Xem các tham số riêng bằng `--help`.

## Credit

| Phương pháp | Tác giả và paper | Người viết code |
|---|---|---|
| Fraudar | Bryan Hooi, Hyun Ah Song, Alex Beutel, Neil Shah, Kijung Shin, Christos Faloutsos. *FRAUDAR: Bounding Graph Fraud in the Face of Camouflage*. KDD 2016. | Bryan Hooi |
| HoloScope | Shenghua Liu, Bryan Hooi, Christos Faloutsos. *HoloScope: Topology-and-Spike Aware Fraud Detection*. CIKM 2017. | Shenghua Liu và nhóm BGT-M (spartan2) |
| EigenSpokes | B. Aditya Prakash, Ashwin Sridharan, Mukund Seshadri, Sridhar Machiraju, Christos Faloutsos. *EigenSpokes: Surprising Patterns and Scalable Community Chipping in Large Graphs*. PAKDD 2010. | Nhóm BGT-M (spartan2) |
| FlowScope | Xiangfeng Li, Shenghua Liu, Zifeng Li, Xiaotian Han, Chuan Shi, Bryan Hooi, He Huang, Xueqi Cheng. *FlowScope: Spotting Money Laundering Based on Graphs*. AAAI 2020. | Nhóm BGT-M (spartan2) |
| Benford-only, Density-only | Ablation của Tianyi Chen, Charalampos E. Tsourakakis. *AntiBenford Subgraphs: Unsupervised Anomaly Detection in Financial Networks*. KDD 2022. | Code tính điểm và peeling: Tianyi Chen, Charalampos E. Tsourakakis (`tsourakakis-lab/antibenford-subgraphs`) |

## Nguồn gốc code

Quy tắc chung cho cả bốn file:

- Dòng nào khác bản gốc đều có dấu `# [PATCH ...]`.
- Chỉ xóa nguyên những hàm mà runner không bao giờ gọi.
- Mọi hàm còn lại giống bản gốc từng dòng.
- SHA-256 tính trên file gốc sau khi đổi CRLF thành LF.

spartan2 là thư viện `https://github.com/BGT-M/spartan2`, lấy ở commit `7089f8b`. Paper AntiBenford (mục 4.1) ghi đã dùng spartan2 cho mọi đối thủ. Lớp `Model`/`DMmodel` lấy từ `spartan/model/_model.py` và giữ lại trong cả ba file spartan2, nhưng đã bỏ các phương thức không dùng: `Model.__init__`, `Model.__create__`, `DMmodel.__init__`, `DMmodel.__create__`, `DMmodel.run`.

### Fraudar

- Nguồn: FRAUDAR v1.1 (12/06/2018), `http://bhooi.github.io/code/camo.zip`, có link trên `https://bhooi.github.io/projects/fraudar/`. Bản gốc viết cho Python 2.
- Bản vá:
  - `np.set_printoptions(threshold='nan')` đổi thành `threshold=sys.maxsize` và thêm `import sys`, vì NumPy mới không nhận `'nan'`.
  - Bỏ `from __future__ import division` (mặc định trong Python 3) và `from MinTree import MinTree` (lớp đã dán vào file).
- Hàm đã xóa:
  - `MinTree.py`: `dump`.
  - `greedy.py`: `listToSparseMatrix`, `readData`, `injectCliqueCamo`, `jaccard`, `getPrecision`, `getRecall`, `getFMeasure`, `getRowPrecision`, `getRowRecall`, `getRowFMeasure`, `sqrtWeightedAveDegree`, `subsetAboveDegree`.
- SHA-256 bản gốc:
  - `greedy.py`: `37ee643cd07f1a962546ae59467f2c821e5baa31739868aa3b9ed9cf3727ad6d`
  - `MinTree.py`: `7a752097b22cce3e26ab3ea7718bd8cc9777e3ecb06dd4a7c00f5cf1e433f942`

### HoloScope

- Nguồn: `spartan/model/holoscope` của spartan2. Repo gốc `shenghua-liu/HoloScope` chỉ chạy Python 2.7, và README của nó chỉ sang spartan2 cho Python 3. So với commit cuối trước khi paper ra (`c3d123c`, 01/05/2022), file chỉ khác ở chỗ `time.clock` đổi thành `time.perf_counter`.
- Bản vá:
  - `dtype=np.int` đổi thành `dtype=int`, vì NumPy 1.24 đã bỏ `np.int`.
  - `np.array(CU)` và `np.array(CV)` đổi thành `list(...)` (2 chỗ), vì từ NumPy 1.24, mảng có các hàng dài ngắn khác nhau sẽ báo lỗi. Code chỉ dùng `len()` và chỉ số nên kết quả không đổi.
  - Các import trong package thay bằng hàm dán vào file: `MinTree` (`mytools/MinTree.py`), `Model`/`DMmodel` và `param_default` (`util/basicutil.py`).
  - Ba import chỉ phục vụ tín hiệu timestamp/rating và đọc file (`MultiEedgePropBiGraph`, `STensor`, `loadedge2sm`) được thay bằng stub nhỏ đặt đúng chỗ import cũ. Các nhánh dùng chúng vẫn nằm trong những hàm được giữ lại nhưng không chạy ở level 0. Nếu bị gọi, stub báo `NotImplementedError` rõ ràng thay vì `NameError`.
- Hàm đã xóa:
  - `holoscopeFraudDect.py`: `score_heristic_level_objects`, `Ptype.ptype2str`, `Ptype.ptypes2str`, `HoloScopeOpt.weightWithDropslop`, `HoloScopeOpt.weightWithIDFprior`, `HoloScopeOpt.evalsusp4ts`, `HoloScopeOpt.evalsusp4rate`, `HoloScopeOpt.tenormatricization`, `HoloScopeOpt.initfastgreedyMD`, `HoloScopeOpt.drawObjectiveCurve`, `HoloScope.__str__`, `HoloScope.anomaly_detection`, `HoloScope.save`.
  - `mytools/MinTree.py`: `getVal`, `setVal`, `dump`.
- SHA-256 bản gốc: `holoscopeFraudDect.py`: `054c2094d5bfe0cfb270cc46e7f38464069af6af6b863f6a3aac927f8d10e593`

### EigenSpokes

- Nguồn: `spartan/model/eigenspokes` của spartan2, không đổi kể từ commit `e3ac9bb` (23/04/2022). Tác giả EigenSpokes không công bố code.
- Bản vá:
  - **Sửa lỗi thuật toán:** `U[k]` và `V[k]` đổi thành `U[:, k]` và `V[:, k]`. Bản gốc lấy hàng thứ k (độ dài k+3) thay vì vector kỳ dị thứ k, nên chỉ trả về được các chỉ số 0..k+2.
  - Import `DMmodel` thay bằng lớp dán vào file.
- Hàm đã xóa: `EigenSpokes.anomaly_detection`, `EigenSpokes.save`.
- SHA-256 bản gốc: `EigenSpokes.py`: `78270392291e188f5b74433ddd75cd3652b6c0d75a59251feaee159fb3f6fb44`

### FlowScope

- Nguồn: `spartan/model/flowscope` của spartan2, không đổi kể từ commit `46692bb` (12/05/2021), tức trước khi paper ra.
- Bản vá:
  - Import `MinTree` (`flowscope/mytools/MinTree.py`) và `DMmodel` thay bằng lớp dán vào file.
  - Bỏ hai import không dùng: `param_default`, `STensor`.
- Hàm đã xóa:
  - `flowscopeFraudDect.py`: `FlowScope.__str__`, `FlowScope.anomaly_detection`.
  - `mytools/MinTree.py`: `index_of`, `dump`.
- SHA-256 bản gốc:
  - `flowscopeFraudDect.py`: `fc05603978a5e1b5aad375caf2effed6fc961efa79c072653ecf31f4e1a26eaf`
  - `mytools/MinTree.py`: `d27a71d46f49d1eaaffa1da1fd3b522648b6e321fa935f01acce9646a6ebaec5`

### Benford-only, Density-only (`run_ablations.py`)

- Nguồn: repo của tác giả AntiBenford `https://github.com/tsourakakis-lab/antibenford-subgraphs`, commit `1057e46`. Hai ablation dùng lại đúng engine của AntiBenford: điểm nút `node_chisquare` và greedy peeling `several_peel_weighted` → `init_heap_dict_weighted` → `peel_by_edge` trên `FibonacciHeap`. Bản C++ `DSD_cpp/` của repo không được dùng.
- Bản vá:
  - **Sửa lỗi thuật toán** trong `several_peel_weighted`: giữa hai lượt peeling, bản gốc bỏ cạnh nếu `set(pair) & set(results[1])` khác rỗng. `pair` chứa cả trọng số, nên trọng số `1.0` bằng node id `1`. Với trọng số đơn vị (Density-only), khi nút 1 thuộc khối đầu thì mọi cạnh còn lại bị xóa. Trên `synthetic_size20`, bản gốc xóa cả 259 cạnh còn lại rồi chia cho 0 ở lượt 2. Đã đổi thành `set(pair[:-1])`.
  - `several_peel_weighted`: dừng vòng lặp khi hết cạnh. Bản gốc gọi `peel_by_edge` trên đồ thị rỗng và chia cho 0, xảy ra khi khối đầu đã lấy hết đồ thị.
  - Hiệu năng, không đổi kết quả: `Node.motif_list` đổi từ list sang dict (giữ thứ tự chèn) để xóa cạnh O(1) thay vì `list.remove` O(bậc). Bản gốc tốn O(Σ bậc²), khoảng 4·10¹⁰ trên Ethereum. Hai dòng dùng nó trong `init_heap_dict_weighted` và `peel_by_edge` đổi theo (`append` → gán khóa, `remove`/`ValueError` → `del`/`KeyError`). `set(results[1])` được tính một lần thay vì cho mỗi cạnh. Đã kiểm tra trên synthetic_size20, synthetic_size50 và hai bộ fixed-price, với cả trọng số đơn vị và trọng số AntiBenford √(s(u)s(v)): `peel_by_edge` bản vá trả về cùng tập nút, cùng thứ tự và cùng mật độ như bản gốc.
  - Import `FibonacciHeap` thay bằng lớp dán vào file. Bỏ các import không dùng: networkx, matplotlib, random, pandas.
- Hàm đã xóa:
  - `fibheap.py`: `FibonacciHeap.find_min`, `FibonacciHeap.merge`.
  - `peel_by_motif.py`: `init_heap_and_dict`, `peel_by_motif`, `kl_divergence`, `multipass_greedy_peel`.
  - `utils.py`: mọi hàm trừ `get_start_digit`.
- SHA-256 bản gốc:
  - `peel_by_motif.py`: `031863e680fdb5f342f1f34dc3c4252df892471c982cc174d559e4e2edaaabd4`
  - `fibheap.py`: `fca838c3db06df1bd89961d3c5ef395b87f7c1ae2491c7815564538643807fa9`
  - `utils.py`: `ef39107430cb37d53f585eeef7063173fe8f2c8cf9499080afb8cd5db1ef80ee`

## Thiết lập và hành vi cần biết khi so sánh

- **Fraudar**:
  - Dùng ma trận nguồn × đích nhị phân, vì Fraudar không dùng trọng số. Hàm chính là `logWeightedAveDegree`, gọi qua `detectMultiple`.
  - Trên synthetic từ size50 trở lên, nó trả về toàn đồ thị. Đây là đúng thuật toán: cả đồ thị có khoảng 32 cạnh/nút, dày hơn một biclique (khoảng 20).
- **HoloScope**:
  - Dùng ma trận nguồn × đích với số giao dịch trên mỗi cặp nút, level 0 (chỉ cấu trúc), các tham số mặc định của spartan2 (`fastgreedy`, `numSing=10`, `qfun='exp'`, `b=32`).
  - `--cols level` (mặc định) lấy các cột thuộc đuôi Pareto như spartan2 báo cáo. `--cols nnz` lấy mọi cột có điểm khác 0, kèm cả camouflage. Câu "Holoscope outputs the whole graph" của paper gợi ý họ dùng cách thứ hai.
  - Nếu hai khối đầu đã lấy hết mọi hàng, code gốc báo lỗi ARPACK ở khối 3. Khi đó runner chạy lại với ít khối hơn và ghi lý do vào `run_info.json`.
- **EigenSpokes**: dùng ma trận nguồn × đích với số giao dịch. Spoke k gồm các hàng và cột có giá trị trong vector kỳ dị thứ k vượt ngưỡng 1/√m và 1/√n.
- **FlowScope**:
  - Dựng đầu vào theo tutorial chính thức của spartan2. Cạnh có trọng số bằng tổng số tiền, cả hai tầng A→M và M→C dùng cùng ma trận tài khoản × tài khoản, `alpha=4`, `maxsize=-1`.
  - Trên synthetic, đồ thị là hai phía (user chỉ gửi, object chỉ nhận), nên tầng giữa M rỗng và khối trả về A ∪ C, tức toàn bộ nút. `run_info.json` ghi `n_middle = 0` cho các khối này.
- **Benford-only / Density-only**:
  - Đồ thị vô hướng, mỗi giao dịch là một cạnh (giao dịch lặp giữa hai tài khoản là cạnh song song), giống AntiBenford.
  - Benford-only (`results/benford_only/`): điểm s(u) là χ² của chữ số đầu các giao dịch của u so với Benford, 8 bậc tự do, như bước 1 của AntiBenford. Nút được cảnh báo khi p-value < `--alpha`/n (Bonferroni, mặc định 0.05). `predictions.csv` là danh sách nút xếp theo s(u) giảm dần, `rank` là thứ hạng nút. Không dùng cấu trúc đồ thị, nên không có "cụm".
  - Density-only (`results/density_only/`): `several_peel_weighted` với điểm mọi nút bằng 1, nên mọi cạnh nặng 1. Đây là greedy densest-subgraph trên cùng engine của AntiBenford, top-k khối. Mặc định báo mọi khối như các baseline khác. `--min-density-ratio r` chỉ giữ khối có e(S)/|S| ≥ r·e(V)/|V|.
  - Trên synthetic, Density-only trả về toàn đồ thị ở size ≥ 50 (1 khối), vì cụm bất thường thưa hơn trung bình đồ thị. Hành vi này cùng loại với Fraudar.
  - `run_info.json` ghi cho mỗi khối (và cho tập nút cảnh báo của Benford-only): số cạnh cảm sinh, mật độ, χ², ψ = χ²/|S|, p-value và histogram chữ số 1–9 (`digit_hist`) để vẽ biểu đồ.
  - `runtime_sec` không gồm phần tính thống kê ghi vào `run_info.json`.
- **Runtime** tính từ sau khi đọc CSV đến khi có tập nút dự đoán, theo đúng quy ước bàn giao. `--seed` cố định vector khởi tạo của ARPACK, nên chạy lại cho cùng kết quả.
