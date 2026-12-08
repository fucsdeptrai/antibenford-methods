# Chạy lại benchmark AntiBenford của nhóm

Đã chạy lại 19 cấu hình. Dự đoán, chỉ số và thống kê khớp lượt trước khi bỏ trường runtime khỏi phép đối chiếu.

| Dữ liệu | Kết quả chính ở hệ số 2 | Runtime thuật toán (giây) |
| --- | --- | ---: |
| [synthetic_size20](synthetic_size20/metrics.json) | F1 = 0.00 | 0.0130 |
| [synthetic_size50](synthetic_size50/metrics.json) | F1 = 1.00 | 0.0610 |
| [synthetic_size80](synthetic_size80/metrics.json) | F1 = 1.00 | 0.0683 |
| [synthetic_size110](synthetic_size110/metrics.json) | F1 = 1.00 | 0.0883 |
| [fixed_price_test](fixed_price_test/metrics.json) | 485 nút cảnh báo nhầm | 0.0134 |
| [fixed_price_chain_test](fixed_price_chain_test/metrics.json) | 491 nút cảnh báo nhầm | 0.0144 |
| [ethereum_clean](ethereum_clean/run_summary.json) | 5 cụm gồm 148 nút | 10.7137 |

[Biểu đồ chữ số Ethereum](ethereum_clean/digit_distribution.png) · [Dự đoán Ethereum](ethereum_clean/predictions.csv)
