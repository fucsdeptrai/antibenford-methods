# Kết quả AntiBenford

Đã chạy 19 cấu hình trên CPU bằng Python 3.11. Hệ số hậu kiểm `2` dùng cho kết quả chính. Hai hệ số `1.5` và `3` dùng để đo độ nhạy trên sáu bộ có nhãn.

## Synthetic ở hệ số 2

| Bộ dữ liệu | Precision | Recall | F1 | Recall theo cụm 6, 7, 8 | Runtime (s) |
| --- | ---: | ---: | ---: | --- | ---: |
| [synthetic_size20](synthetic_size20/metrics.json) | 0.00 | 0.00 | 0.00 | 0.00 / 0.00 / 0.00 | 0.0143 |
| [synthetic_size50](synthetic_size50/metrics.json) | 1.00 | 1.00 | 1.00 | 1.00 / 1.00 / 1.00 | 0.0603 |
| [synthetic_size80](synthetic_size80/metrics.json) | 1.00 | 1.00 | 1.00 | 1.00 / 1.00 / 1.00 | 0.0725 |
| [synthetic_size110](synthetic_size110/metrics.json) | 1.00 | 1.00 | 1.00 | 1.00 / 1.00 / 1.00 | 0.0909 |

Ở cỡ 20, greedy peeling chọn ứng viên gồm 527 nút. Ψ của ứng viên bằng 0.0153, gần mức 0.0143 của đồ thị đầu vào, nên bước hậu kiểm loại ứng viên.

## Fixed-price ở hệ số 2

| Bộ dữ liệu | Số nút cảnh báo nhầm | Tỷ lệ dương tính giả | Qua kiểm thử âm | Runtime (s) |
| --- | ---: | ---: | --- | ---: |
| [fixed_price_test](fixed_price_test/metrics.json) | 485 | 60.55% | Không | 0.0144 |
| [fixed_price_chain_test](fixed_price_chain_test/metrics.json) | 491 | 59.88% | Không | 0.0144 |

## Độ nhạy theo hệ số hậu kiểm

| Bộ dữ liệu | Chỉ số | Hệ số 1.5 | Hệ số 2 | Hệ số 3 |
| --- | --- | ---: | ---: | ---: |
| synthetic_size20 | F1 | 0.00 | 0.00 | 0.00 |
| synthetic_size50 | F1 | 1.00 | 1.00 | 1.00 |
| synthetic_size80 | F1 | 1.00 | 1.00 | 1.00 |
| synthetic_size110 | F1 | 1.00 | 1.00 | 1.00 |
| fixed_price_test | Số nút cảnh báo nhầm | 485 | 485 | 485 |
| fixed_price_chain_test | Số nút cảnh báo nhầm | 491 | 491 | 491 |

Ba hệ số đã thử cho cùng F1 và cùng số cảnh báo nhầm trên từng bộ. Cả hai kịch bản giao dịch hợp lệ đồng giá vẫn phát sinh cảnh báo ở mọi hệ số.

## Ethereum dùng chung

Phân tích 1.697.301 giao dịch trên 76.873 nút. Ψ toàn mạng là 0.6635. Năm cụm được giữ gồm 148 nút để khảo sát.

| Cụm | Số nút | Giao dịch nội bộ | Ψ của cụm | Ψ của đồ thị còn lại | Chữ số đầu phổ biến nhất |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 16 | 18.476 | 6491.70 | 0.6635 | 4 (79.2%) |
| 2 | 4 | 24.011 | 14770.28 | 0.6558 | 4 (53.9%) |
| 3 | 21 | 10.351 | 1695.68 | 0.6986 | 5 (52.1%) |
| 4 | 21 | 7.277 | 512.10 | 0.3828 | 1 (49.4%) |
| 5 | 86 | 6.999 | 51.75 | 0.2797 | 2 (34.8%) |

Runtime thuật toán là 10.09 giây. Tổng thời gian lượt đo là 25.29 giây, gồm đọc CSV và xuất biểu đồ với bộ nhớ đệm phông chữ mới. RAM đỉnh của tiến trình là 250 MB. Môi trường đo là Python 3.11.9 trên Darwin arm64.

[ID nút theo cụm](ethereum_clean/predictions.csv) · [Biểu đồ chữ số 1–9](ethereum_clean/digit_distribution.png) · [Thống kê chi tiết](ethereum_clean/run_summary.json) · [Số đo tài nguyên](ethereum_clean/execution_resources.json)

## Kiểm chứng

Sáu kiểm thử đơn vị đã qua. Cả 19 cấu hình được đối chiếu với CSV đầu vào về ID, kích thước cụm và số giao dịch theo chữ số. Chạy lại synthetic cỡ 80 và Ethereum cho cùng dự đoán và thứ hạng.
