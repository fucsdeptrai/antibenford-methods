# Bảng Ablation rút gọn

Đồ thị đơn, chế độ có ngưỡng. F1 tính theo nút trên các bộ Synthetic. Hai bộ đồng giá có toàn bộ ví hợp lệ nên dùng số ví cảnh báo nhầm (FP). Cột ETH là số ví được gắn cờ.

| Phương pháp | F1 cỡ 20 / 50 / 80 / 110 | FP phở / chuỗi | Ví ETH |
| --- | --- | ---: | ---: |
| AntiBenford (AB) | 0,000 / 1,000 / 1,000 / 1,000 | 12 / 20 | 41 |
| AB-thm2 | 0,000 / 1,000 / 1,000 / 1,000 | 0 / 20 | 0 |
| Benford-only | 0,125 / 0,917 / 0,998 / 0,998 | 1 / 20 | 4.984 |
| Density-only | 0,000 / 0,000 / 0,000 / 0,000 | 0 / 0 | 1.134 |

- AB-thm2 giữ nguyên F1 trên cả bốn cỡ Synthetic. Cấu hình này giảm cảnh báo nhầm ở tiệm phở từ 12 xuống 0, còn chuỗi vẫn có 20 cảnh báo.
- Density-only trả 0 cảnh báo ở hai bộ âm và F1 bằng 0 ở cả bốn cỡ. Kết quả cho thấy cần đọc hai nhóm chỉ số cùng nhau.
- Các số trên dùng ngưỡng của ablation đồ thị đơn. Benchmark chính dùng hậu kiểm so với đồ thị còn lại, nên cho số cảnh báo khác.

[Bảng đầy đủ](../ablation_study_simple/tables/ablation_table.md) · [Số đo Synthetic và bộ âm](../ablation_study_simple/raw_runs.csv) · [Kết quả Ethereum](../ablation_study_simple/)
