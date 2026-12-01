# Method Integration Contract

Tài liệu này quy định định dạng dữ liệu vào, kết quả đầu ra và cách đánh giá
chung cho mọi phương pháp. Mục tiêu là để các implementation có thể chạy và
so sánh trên cùng một pipeline.

## Datasets

Các file đầu vào nằm trong thư mục `data/`:

| File | Mục đích |
|---|---|
| `synthetic_size20.csv` | Synthetic với mỗi planted cluster có 20 node |
| `synthetic_size50.csv` | Synthetic với mỗi planted cluster có 50 node |
| `synthetic_size80.csv` | Synthetic với mỗi planted cluster có 80 node |
| `synthetic_size110.csv` | Synthetic với mỗi planted cluster có 110 node |
| `fixed_price_test.csv` | Mạng nền Benford có tiệm phở nhận giao dịch đồng giá 50.000đ |
| `fixed_price_chain_test.csv` | Kịch bản mở rộng gồm 20 cửa hàng chuỗi chuyển đồng giá 500.000đ |

Mỗi synthetic dataset có chín cluster: sáu cluster bình thường và ba planted
cluster. Hậu tố `size` là kích thước của từng planted cluster, nên tổng số
anomaly node trong ground truth là ba lần giá trị này.

## Input schema

Mỗi file dữ liệu có đúng ba cột:

```csv
source,target,amount
u_c0_000,o_c0_000,1834
```

- `source` và `target` là ID node duy nhất trong dataset.
- `amount` là số nguyên dương.
- Synthetic không chứa self-loop hoặc duplicate edge.
- Không được dùng file trong `labels/` làm feature hoặc input cho thuật toán.

Graph được lưu theo chiều `source -> target`. Phương pháp có thể chuyển thành
graph vô hướng nếu cần, nhưng phải áp dụng cùng một quy tắc cho tất cả dataset.

## Prediction schema

Mỗi phương pháp phải xuất một CSV có tối thiểu cột `node_id`. Cột `rank` là
tùy chọn nhưng nên dùng khi phương pháp trả về nhiều subgraph:

```csv
rank,node_id
1,u_c6_000
1,o_c6_000
2,u_c7_000
```

- `rank` bắt đầu từ 1 và biểu diễn thứ tự subgraph được phát hiện.
- `node_id` phải giữ nguyên ID trong input.
- Một node chỉ nên xuất hiện một lần.
- Có thể thêm các cột như `score`, `density` hoặc `method`; evaluator sẽ bỏ
  qua các cột bổ sung.
- Với synthetic, dùng tối đa top-3 subgraph.
- Với fixed-price, xuất mọi node mà phương pháp cảnh báo.

File mẫu nằm tại `templates/predictions_template.csv`.

## Runtime

`runtime_sec` đo thời gian thực thi thuật toán:

1. Bắt đầu sau khi đọc xong CSV.
2. Kết thúc khi đã có tập node dự đoán.
3. Không tính thời gian ghi prediction ra file.

Nếu cần đo toàn bộ pipeline, lưu thêm một giá trị riêng; không thay thế
`runtime_sec` dùng trong bảng so sánh.

## Evaluation

Ground truth nằm trong `labels/` và chỉ được sử dụng sau khi đã tạo prediction.

Ví dụ đánh giá kết quả trên `synthetic_size80`:

```powershell
python src/evaluate.py `
  --labels labels/synthetic_size80_labels.csv `
  --predictions results/synthetic_size80_predictions.csv `
  --runtime-sec 1.42 `
  --output results/synthetic_size80_metrics.json
```

Evaluator xuất các chỉ số:

- TP, FP và FN
- Precision, Recall và F1
- Recall của từng planted cluster
- False-positive rate
- Runtime
- Số node không tồn tại trong input

Đối với hai fixed-price test, sử dụng các trường sau thay vì F1:

- `false_positive_nodes`
- `false_positive_rate`
- `alert_count`
- `negative_test_pass`

## Expected deliverables

Mỗi phương pháp cần trả lại cho từng dataset:

```text
predictions.csv
metrics.json
```

Chạy đủ bốn synthetic dataset và fixed-price test.

## Validation checklist

- Thuật toán chỉ đọc file trong `data/`.
- Prediction có cột `rank,node_id`.
- Node ID không bị đổi tên.
- Không có node ngoài input.
- Không có duplicate node trong prediction.
- Runtime được đo theo cùng quy ước.
- Metrics được tạo bằng `src/evaluate.py`.

