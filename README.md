# Thử nghiệm AntiBenford

Repo dùng chung cho nhóm thử phương pháp trên giao dịch synthetic, giao dịch đồng giá hợp lệ và mạng Ethereum. Dữ liệu benchmark, nhãn và trình chấm điểm nằm trong `AntiBenford_Data_Handoff_v2/`. File [Ethereum dùng chung](data/ethereum_clean.csv) có 1.697.301 giao dịch và dùng được ngay sau khi clone.

## Bắt đầu

Chạy các lệnh sau từ thư mục gốc của repo. Các script benchmark chỉ cần Python, đã kiểm tra với Python 3.11.

```bash
python3 AntiBenford_Data_Handoff_v2/src/validate_data.py \
  --data-dir AntiBenford_Data_Handoff_v2/data \
  --labels-dir AntiBenford_Data_Handoff_v2/labels \
  --metadata-dir AntiBenford_Data_Handoff_v2/metadata
```

Validator in thống kê JSON của cả sáu bộ benchmark. Xem mô tả kịch bản, quy ước tích hợp và số liệu trong [hướng dẫn dữ liệu](AntiBenford_Data_Handoff_v2/README_DATA.md), [quy ước bàn giao](AntiBenford_Data_Handoff_v2/docs/METHOD_HANDOFF.md) và [bảng thống kê](AntiBenford_Data_Handoff_v2/reports/data_summary.md).

## Phân công

| Thành viên | Mã cần bổ sung | Nhánh làm việc |
| --- | --- | --- |
| Hồng Phúc | `methods/run_antibenford.py` gồm điểm nút, trọng số cạnh, greedy peeling và hậu kiểm cụm | `method/antibenford` |
| Phạm Phát | `methods/run_Holoscope.py`, `methods/run_eigenspokes.py`, `methods/run_flowscope.py` cho các baseline HoloScope, EigenSpokes, FlowScope (spartan2 release 0.1.3-post4) | `method/baselines-spartan2` |
| Anh Pha | `methods/run_ablations.py` cho Benford-only và Density-only | `method/ablations` |

Tạo nhánh từ `main` rồi mở pull request về `main`. Bảng trên ghi đường dẫn đích cho mã của từng người.

## Xuất dự đoán và chấm điểm

1. Đọc giao dịch từ CSV có `source,target,amount`. Giữ nguyên ID từ đầu vào trong dự đoán và chỉ dùng nhãn sau khi đã tạo dự đoán.
2. Xuất `predictions.csv` với hai cột `rank,node_id` và mỗi ID xuất hiện một lần. `rank` bắt đầu từ 1 và là thứ hạng cụm, hoặc thứ hạng nút nếu phương pháp trả về danh sách nút. Dùng tối đa ba cụm trên mỗi bộ synthetic cho các phương pháp tìm cụm. Trên từng bộ fixed-price, xuất tất cả nút được cảnh báo. Nếu tập dự đoán rỗng, ghi hàng tiêu đề.
3. Lưu kết quả ở `results/<method>/<dataset>/`. Dùng `antibenford`, `holoscope`, `eigenspokes`, `flowscope`, `benford_only` hoặc `density_only` làm tên phương pháp, và tên file đầu vào bỏ đuôi `.csv` làm tên dataset.

Ví dụ chấm dự đoán AntiBenford sau khi đã chạy trên `synthetic_size80`.

```bash
python3 AntiBenford_Data_Handoff_v2/src/evaluate.py \
  --labels AntiBenford_Data_Handoff_v2/labels/synthetic_size80_labels.csv \
  --predictions results/antibenford/synthetic_size80/predictions.csv \
  --output results/antibenford/synthetic_size80/metrics.json
```

Khi so sánh runtime, truyền số giây thực đo qua `--runtime-sec`. Bắt đầu tính sau khi đọc CSV, dừng khi có tập nút dự đoán, trước khi ghi file.

| Nhóm dữ liệu | Kết quả cần bàn giao |
| --- | --- |
| Bốn bộ synthetic | `predictions.csv` và `metrics.json` với Precision, Recall, F1, recall từng cụm và runtime |
| Hai bộ fixed-price | `predictions.csv` và `metrics.json` với số nút cảnh báo nhầm, tỷ lệ dương tính giả và `negative_test_pass` |
| Ethereum | `predictions.csv`, runtime và biểu đồ tần suất chữ số đầu 1–9. Dùng thứ hạng trong CSV để đọc danh sách cụm ví. |
