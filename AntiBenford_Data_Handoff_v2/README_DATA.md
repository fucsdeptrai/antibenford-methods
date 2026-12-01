# AntiBenford Data Handoff

Gói này cung cấp dữ liệu, nhãn chuẩn, script sinh dữ liệu và bộ chấm điểm dùng
chung cho các phương pháp AntiBenford. Thuật toán chỉ được đọc file trong
`data/`; các file trong `labels/` chỉ dùng sau khi đã tạo prediction.

## Danh sách dữ liệu

| Data | Labels | Mục đích |
|---|---|---|
| `data/synthetic_size20.csv` | `labels/synthetic_size20_labels.csv` | Cụm bất thường 20 node |
| `data/synthetic_size50.csv` | `labels/synthetic_size50_labels.csv` | Cụm bất thường 50 node |
| `data/synthetic_size80.csv` | `labels/synthetic_size80_labels.csv` | Cụm bất thường 80 node |
| `data/synthetic_size110.csv` | `labels/synthetic_size110_labels.csv` | Cụm bất thường 110 node |
| `data/fixed_price_test.csv` | `labels/fixed_price_labels.csv` | Negative test tiệm phở 50.000đ trên mạng nền Benford |
| `data/fixed_price_chain_test.csv` | `labels/fixed_price_chain_labels.csv` | Kịch bản mở rộng chuỗi 20 cửa hàng chuyển đồng giá 500.000đ |

Mỗi file giao dịch có đúng ba cột:

```csv
source,target,amount
normal_user_0000,normal_merchant_001,1834
```

File nhãn có các cột `node_id,is_anomaly,cluster_id,node_type,planted_digit`.
Toàn bộ node trong hai fixed-price test có `is_anomaly = 0`.

## Sinh lại dữ liệu

Chạy từ thư mục gốc của gói:

```powershell
python src/generate_synthetic.py
python src/generate_fixed_price.py
python src/validate_data.py
```

Các generator dùng seed cố định và ghi cấu hình vào `metadata/`.

## Prediction và chấm điểm

Prediction phải là CSV có cột `node_id`. Có thể thêm `rank`, `score` hoặc các
cột mô tả khác; evaluator sẽ bỏ qua các cột không dùng.

```powershell
python src/evaluate.py `
  --labels labels/synthetic_size80_labels.csv `
  --predictions results/pred_antibenford_size80.csv `
  --runtime-sec 1.25 `
  --output results/result_size80.json
```

Evaluator trả về Precision, Recall, F1, recall theo từng cụm bất thường,
false-positive rate và runtime. Với fixed-price test, kết quả đạt khi
`negative_test_pass = true`, tức là không có node nào bị báo động.

Quy ước tích hợp chi tiết nằm trong `docs/METHOD_HANDOFF.md`.
