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
| Phạm Phát | `methods/run_fraudar.py` cho baseline Fraudar | `method/fraudar` |
| Anh Pha | `methods/run_ablations.py` cho Benford-only và Density-only | `method/ablations` |

Tạo nhánh từ `main` rồi mở pull request về `main`. Bảng trên ghi đường dẫn đích cho mã của từng người.

## Xuất dự đoán và chấm điểm

1. Đọc giao dịch từ CSV có `source,target,amount`. Giữ nguyên ID từ đầu vào trong dự đoán và chỉ dùng nhãn sau khi đã tạo dự đoán.
2. Xuất `predictions.csv` với hai cột `rank,node_id` và mỗi ID xuất hiện một lần. `rank` bắt đầu từ 1 và là thứ hạng cụm, hoặc thứ hạng nút nếu phương pháp trả về danh sách nút. Dùng tối đa ba cụm trên mỗi bộ synthetic cho các phương pháp tìm cụm. Trên từng bộ fixed-price, xuất tất cả nút được cảnh báo. Nếu tập dự đoán rỗng, ghi hàng tiêu đề.
3. Lưu kết quả ở `results/<method>/<dataset>/`. Dùng `antibenford`, `fraudar`, `benford_only` hoặc `density_only` làm tên phương pháp, và tên file đầu vào bỏ đuôi `.csv` làm tên dataset.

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

## Chạy AntiBenford

Chạy từ thư mục gốc của repo. Ví dụ với `synthetic_size80`, dùng hệ số hậu kiểm `2` và lấy tối đa ba cụm.

```bash
python3 methods/run_antibenford.py \
  --input AntiBenford_Data_Handoff_v2/data/synthetic_size80.csv \
  --output-dir results/antibenford/synthetic_size80 \
  --psi-ratio 2 --max-clusters 3
```

Lấy `runtime_sec` từ `run_summary.json` cùng thư mục rồi truyền cho evaluator khi chấm. Với fixed-price, bỏ đối số `--max-clusters` để ghi mọi cụm được chấp nhận. Để đo độ nhạy, chạy lại sáu bộ có nhãn với hệ số `1.5` và `3`, lưu vào `sensitivity/psi_1_5/` và `sensitivity/psi_3/` bên trong thư mục kết quả từng bộ.

Để chạy toàn bộ Ethereum và xuất biểu đồ PNG, cài `matplotlib` trong môi trường Python rồi chạy lệnh sau.

```bash
python3 methods/run_antibenford.py \
  --input data/ethereum_clean.csv \
  --output-dir results/antibenford/ethereum_clean \
  --psi-ratio 2 --max-clusters 5 --plot
```

Runner đếm chữ số từ mọi giao dịch hợp lệ của từng nút và dùng một cạnh vô hướng cho mỗi cặp nút khi tìm cụm. Sau mỗi cụm được chấp nhận, runner loại các nút của cụm và tính lại điểm trên phần còn lại. Hệ số hậu kiểm so sánh \(\chi^2\) trên mỗi nút của ứng viên với giá trị tương ứng của phần đồ thị còn lại.
