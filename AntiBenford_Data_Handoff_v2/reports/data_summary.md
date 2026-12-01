# Thống kê dữ liệu AntiBenford

Bảng này được sinh trực tiếp từ các file CSV đã qua validator.

| Dataset | Nodes | Anomaly nodes | Transactions | Internal | Cross-cluster | Chi-square | Chi-square / node |
|---|---:|---:|---:|---:|---:|---:|---:|
| fixed_price_chain_test | 820 | 0 | 5980 | 5980 | 0 | 276.431 | 0.337 |
| fixed_price_test | 801 | 0 | 5850 | 5600 | 250 | 105.062 | 0.131 |
| synthetic_size110 | 810 | 330 | 33400 | 18675 | 14725 | 2011.370 | 2.483 |
| synthetic_size20 | 540 | 60 | 16200 | 9900 | 6300 | 7.715 | 0.014 |
| synthetic_size50 | 630 | 150 | 20347 | 11475 | 8872 | 174.883 | 0.278 |
| synthetic_size80 | 720 | 240 | 25815 | 14400 | 11415 | 720.687 | 1.001 |

## Cách đọc

- `Anomaly nodes` là ground truth của ba planted biclique trong synthetic.
- `Internal` là số cạnh nằm trong cùng cluster; `Cross-cluster` là cạnh nhiễu giữa các cluster.
- Chi-square được tính trên histogram chữ số đầu của toàn bộ dataset so với Benford.
- Các fixed-price test có toàn bộ ground truth âm; tiệm phở 50.000đ và chuỗi cửa hàng 500.000đ được đặt trong mạng nền Benford để đo false positive.

Chi tiết phân phối từng chữ số nằm trong `digit_distribution.csv`.
