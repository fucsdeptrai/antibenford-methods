# Baseline cho AntiBenford

Thư mục này chứa ba phương pháp tìm subgraph dày dùng để so sánh với AntiBenford.

| File | Phương pháp | Paper so sánh trên |
|---|---|---|
| `run_eigenspokes.py` | EigenSpokes | Synthetic (Hình 2), runtime Ethereum (Hình 5b) |
| `run_Holoscope.py` | HoloScope | Synthetic (Hình 2), runtime Ethereum (Hình 5b) |
| `run_flowscope.py` | FlowScope | Ethereum (mục 4.3), runtime (Hình 5b) |
| `_common.py` | Đọc CSV, dựng ma trận, đo runtime, ghi kết quả | |

Mỗi file `run_*.py` chứa nguyên văn code thuật toán của tác giả trong các khối `# ORIGINAL: ...`. Khối `# RUNNER` ở cuối file chỉ đọc và ghi dữ liệu, không có logic thuật toán.

## Cách chạy

Chạy từ thư mục gốc của repo. Không truyền tham số thì chạy cả sáu bộ benchmark trong `data/`:

```bash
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
| HoloScope | Shenghua Liu, Bryan Hooi, Christos Faloutsos. *HoloScope: Topology-and-Spike Aware Fraud Detection*. CIKM 2017. | Shenghua Liu và nhóm BGT-M (spartan2) |
| EigenSpokes | B. Aditya Prakash, Ashwin Sridharan, Mukund Seshadri, Sridhar Machiraju, Christos Faloutsos. *EigenSpokes: Surprising Patterns and Scalable Community Chipping in Large Graphs*. PAKDD 2010. | Nhóm BGT-M (spartan2) |
| FlowScope | Xiangfeng Li, Shenghua Liu, Zifeng Li, Xiaotian Han, Chuan Shi, Bryan Hooi, He Huang, Xueqi Cheng. *FlowScope: Spotting Money Laundering Based on Graphs*. AAAI 2020. | Nhóm BGT-M (spartan2) |

## Nguồn gốc code

Quy tắc chung cho cả ba file:

- Dòng nào khác bản gốc đều có dấu `# [PATCH ...]`.
- Chỉ xóa nguyên những hàm mà runner không bao giờ gọi.
- Mọi hàm còn lại giống bản gốc từng dòng.
- SHA-256 tính trên file gốc sau khi đổi CRLF thành LF.

spartan2 là thư viện `https://github.com/stair-team/spartan2` (trước đây là `BGT-M/spartan2`), lấy ở release [`0.1.3-post4`](https://github.com/stair-team/spartan2/releases/tag/0.1.3-post4) (commit `c9e48a8`, 20/12/2021), bản phát hành cuối trước khi code AntiBenford hoàn thành (15/02/2022). Paper AntiBenford (mục 4.1) ghi đã dùng spartan2 cho mọi đối thủ. Lớp `Model`/`DMmodel` lấy từ `spartan/model/_model.py` và giữ lại trong cả ba file, nhưng đã bỏ các phương thức không dùng: `Model.__init__`, `Model.__create__`, `DMmodel.__init__`, `DMmodel.__create__`, `DMmodel.run`.

### HoloScope

- Nguồn: `spartan/model/holoscope` của spartan2 ở release `0.1.3-post4`. Repo gốc `shenghua-liu/HoloScope` chỉ chạy Python 2.7, và README của nó chỉ sang spartan2 cho Python 3.
- Bản vá:
  - `time.clock()` đổi thành `time.perf_counter()` (3 chỗ, chỉ dùng để in thời gian), vì Python 3.8 đã bỏ `time.clock`. Bản spartan2 sau này cũng sửa đúng như vậy.
  - `dtype=np.int` đổi thành `dtype=int`, vì NumPy 1.24 đã bỏ `np.int`.
  - `np.array(CU)` và `np.array(CV)` đổi thành `list(...)` (2 chỗ), vì từ NumPy 1.24, mảng có các hàng dài ngắn khác nhau sẽ báo lỗi. Code chỉ dùng `len()` và chỉ số nên kết quả không đổi.
  - Các import trong package thay bằng hàm dán vào file: `MinTree` (`mytools/MinTree.py`), `Model`/`DMmodel` và `param_default` (`util/basicutil.py`).
  - Ba import chỉ phục vụ tín hiệu timestamp/rating và đọc file (`MultiEedgePropBiGraph`, `STensor`, `loadedge2sm`) được thay bằng stub nhỏ đặt đúng chỗ import cũ. Các nhánh dùng chúng vẫn nằm trong những hàm được giữ lại nhưng không chạy ở level 0. Nếu bị gọi, stub báo `NotImplementedError` rõ ràng thay vì `NameError`.
- Hàm đã xóa:
  - `holoscopeFraudDect.py`: `score_heristic_level_objects`, `Ptype.ptype2str`, `Ptype.ptypes2str`, `HoloScopeOpt.weightWithDropslop`, `HoloScopeOpt.weightWithIDFprior`, `HoloScopeOpt.evalsusp4ts`, `HoloScopeOpt.evalsusp4rate`, `HoloScopeOpt.tenormatricization`, `HoloScopeOpt.initfastgreedyMD`, `HoloScopeOpt.drawObjectiveCurve`, `HoloScope.__str__`, `HoloScope.anomaly_detection`, `HoloScope.save`.
  - `mytools/MinTree.py`: `getVal`, `setVal`, `dump`.
- SHA-256 bản gốc: `holoscopeFraudDect.py`: `4b4541cdb2f843005c4c29e3dbe129b990d6716d8da1615e4cddaa8195187e9a`

### EigenSpokes

- Nguồn: `spartan/model/eigenspokes/EigenSpokes.py` của spartan2 ở release `0.1.3-post4` (file sửa lần cuối ở commit `32bc716`, 10/08/2020). Tác giả EigenSpokes không công bố code.
- Vì sao dùng bản này: đây là bản trong release spartan2 cuối cùng trước khi code AntiBenford của tác giả hoàn thành (15/02/2022). Ngày 23/04/2022 file được viết lại (commit `e3ac9bb`, "fix EigenSpokes"), nên bản mới không thể là bản paper đã chạy. Chạy thử trên 10 bộ synthetic sinh với seed khác nhau, chỉ bản 2020 có cùng hình dạng đường F1 với Hình 2 (lên ở cỡ 50, giảm ở cỡ 110). Bản 2022 cho F1 = 0 ở mọi cỡ.
- Bản vá: import `DMmodel` thay bằng lớp dán vào file.
- Hàm đã xóa: `EigenSpokes.anomaly_detection`, `EigenSpokes.save`.
- Code gốc giữ nguyên cả những chỗ có vẻ là lỗi: `y` lấy từ `U` chứ không từ `V`, ngưỡng của hàng dùng `n_col`.
- Chạy đúng như spartan2, không vá hành vi: ma trận nguồn × đích với số giao dịch, `run(k=10)` mặc định, chỉ trả nút phía gửi. Trên synthetic, F1 lệch Hình 2 trung bình 0,16 (0,35 / 0,40 / 0,30 / 0,19 so với 0,29 / 0,58 / 0,55 / 0,33). Paper không ghi cách dựng ma trận, nên phần lệch này được giữ nguyên, không chỉnh cho khớp.
- SHA-256 bản gốc: `EigenSpokes.py`: `2021d56d22a890c031562d06eefa829ee79d6c5290f444a2309380fb18862e16`

### FlowScope

- Nguồn: `spartan/model/flowscope` của spartan2 ở release `0.1.3-post4` (file sửa lần cuối ở commit `46692bb`, 12/05/2021).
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

- **HoloScope**:
  - Dùng ma trận nguồn × đích với số giao dịch trên mỗi cặp nút, level 0 (chỉ cấu trúc), các tham số mặc định của spartan2 (`fastgreedy`, `numSing=10`, `qfun='exp'`, `b=32`).
  - `--cols nnz` (mặc định) lấy mọi cột có điểm khác 0, kèm cả camouflage. Đây là cách khớp câu "Holoscope outputs the whole graph" và Hình 2 của paper. `--cols level` chỉ lấy các cột thuộc đuôi Pareto như spartan2 báo cáo.
  - Nếu hai khối đầu đã lấy hết mọi hàng, code gốc báo lỗi ARPACK ở khối 3. Khi đó runner chạy lại với ít khối hơn và ghi lý do vào `run_info.json`.
- **EigenSpokes**: dùng ma trận nguồn × đích với số giao dịch, gọi `run(k=--num-sing)` một lần (mặc định 10 như spartan2). Kết quả là các nút gửi có giá trị nằm ngoài dải ±1/√(n_col+1) ở vector kỳ dị trái thứ k hoặc k−1; bản gốc không trả nút nhận. `-k/--blocks` không dùng cho EigenSpokes.
- **FlowScope**:
  - Dựng đầu vào theo tutorial chính thức của spartan2. Cạnh có trọng số bằng tổng số tiền, cả hai tầng A→M và M→C dùng cùng ma trận tài khoản × tài khoản, `alpha=4`, `maxsize=-1`.
  - Trên synthetic, đồ thị là hai phía (user chỉ gửi, object chỉ nhận), nên tầng giữa M rỗng và khối trả về A ∪ C, tức toàn bộ nút. `run_info.json` ghi `n_middle = 0` cho các khối này.
- **Runtime** tính từ sau khi đọc CSV đến khi có tập nút dự đoán, theo đúng quy ước bàn giao.
- **Seed**: từ SciPy 1.15, `svds` lấy vector khởi tạo ARPACK từ `np.random.default_rng()` nên `np.random.seed` không còn tác dụng, và vector kỳ dị đổi giữa các lần chạy. `_common.seeded_svds` truyền `rng=default_rng(--seed)` vào mọi lời gọi `svds` của code gốc mà không sửa code gốc. Nhờ vậy chạy lại cho cùng kết quả.

## So sánh theo thiết lập của paper

`python AntiBenford_Data_Handoff_v2/paper_comparison/run_paper_comparison.py` chạy AntiBenford (top-3, không hậu kiểm, runner commit `ec04be2`) và ba baseline trên bốn bộ synthetic với cấu hình cố định, rồi ghi `results/paper_comparison/` gồm kết quả từng phương pháp, `summary.md`, `summary.csv`, `fig2_paper_methods.png` (Hình 2, so với số paper) và `f1_all_methods.png`.
