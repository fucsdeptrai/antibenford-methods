# Baseline cho AntiBenford

Thư mục này chứa bốn phương pháp tìm subgraph dày dùng để so sánh với AntiBenford.

| File | Phương pháp | Paper so sánh trên |
|---|---|---|
| `run_eigenspokes.py` | EigenSpokes | Synthetic (Hình 2), runtime Ethereum (Hình 5b) |
| `run_Holoscope.py` | HoloScope | Synthetic (Hình 2), runtime Ethereum (Hình 5b) |
| `run_flowscope.py` | FlowScope | Ethereum (mục 4.3), runtime (Hình 5b) |
| `run_fraudar.py` | Fraudar | Không có trong paper |
| `_common.py` | Đọc CSV, dựng ma trận, đo runtime, ghi kết quả | |

Mỗi file `run_*.py` chứa nguyên văn code thuật toán của tác giả trong các khối `# ORIGINAL: ...`. Khối `# RUNNER` ở cuối file chỉ đọc và ghi dữ liệu, không có logic thuật toán.

## Cách chạy

Chạy từ thư mục gốc của repo. Không truyền tham số thì chạy cả sáu bộ benchmark trong `data/`:

```bash
python AntiBenford_Data_Handoff_v2/methods/run_fraudar.py
python AntiBenford_Data_Handoff_v2/methods/run_Holoscope.py synthetic_size80
python AntiBenford_Data_Handoff_v2/methods/run_eigenspokes.py
python AntiBenford_Data_Handoff_v2/methods/run_flowscope.py data/ethereum_clean.csv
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

## Nguồn gốc code

Quy tắc chung cho cả bốn file:

- Dòng nào khác bản gốc đều có dấu `# [PATCH ...]`.
- Chỉ xóa nguyên những hàm mà runner không bao giờ gọi. Mỗi chỗ xóa có dòng `# [REMOVED: never called here] def <tên>`.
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
- **Runtime** tính từ sau khi đọc CSV đến khi có tập nút dự đoán, theo đúng quy ước bàn giao. `--seed` cố định vector khởi tạo của ARPACK, nên chạy lại cho cùng kết quả.
