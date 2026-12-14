# Kết quả thực nghiệm AntiBenford

## Benchmark của nhóm

Đã kiểm chứng 42 tổ hợp chính gồm 6 phương pháp trên 7 bộ dữ liệu, 12 lượt đo độ nhạy hệ số hậu kiểm của AntiBenford, 112 cấu hình ablation và 4 lượt bổ sung HoloScope với `--cols nnz`. Sáu bộ có nhãn được chấm bằng `evaluate.py`. Các bộ Ethereum của tác giả và của nhóm dùng số ví được cảnh báo, runtime và phân phối chữ số đầu. [CSV tổng hợp](benchmark_comparison.csv)

### Synthetic có nhãn

Cỡ là số ví trong mỗi cụm bất thường cài sẵn. Mỗi bộ có ba cụm dương tính với ID 6, 7 và 8. Các bảng synthetic và đồng giá dưới đây chấm theo ví bằng `evaluate.py` trên lần chạy cũ của ba đối thủ. Lần chạy lại bằng spartan2 release 0.1.3-post4, chấm theo cách của paper (Hình 2, tính cả ví gửi lẫn ví nhận), nằm ở [paper_comparison/summary.md](paper_comparison/summary.md).

| Phương pháp | F1 cỡ 20 | F1 cỡ 50 | F1 cỡ 80 | F1 cỡ 110 |
| --- | ---: | ---: | ---: | ---: |
| AntiBenford | 0,000 | 1,000 | 1,000 | 1,000 |
| HoloScope | 0,190 | 0,333 | 0,401 | 0,455 |
| EigenSpokes | 0,000 | 0,000 | 0,553 | 0,982 |
| FlowScope | 0,200 | 0,385 | 0,500 | 0,579 |
| Benford-only | 0,125 | 0,917 | 0,998 | 0,998 |
| Density-only | 0,200 | 0,385 | 0,500 | 0,579 |

Các bảng chi tiết ghi Precision, Recall, số ví được tìm đúng (TP), cảnh báo nhầm (FP), bỏ sót (FN), recall từng cụm và thời gian thuật toán.

<details>
<summary>Cỡ 20 · 60 ví bất thường</summary>

| Phương pháp | Precision | Recall | F1 | TP | FP | FN | Recall cụm 6 / 7 / 8 | Runtime (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AntiBenford | 0,000 | 0,000 | 0,000 | 0 | 0 | 60 | 0,000 / 0,000 / 0,000 | 0,0127 |
| HoloScope | 0,116 | 0,533 | 0,190 | 32 | 245 | 28 | 0,550 / 0,550 / 0,500 | 0,1514 |
| EigenSpokes | 0,000 | 0,000 | 0,000 | 0 | 402 | 60 | 0,000 / 0,000 / 0,000 | 0,0135 |
| FlowScope | 0,111 | 1,000 | 0,200 | 60 | 480 | 0 | 1,000 / 1,000 / 1,000 | 0,1650 |
| Benford-only | 1,000 | 0,067 | 0,125 | 4 | 0 | 56 | 0,000 / 0,050 / 0,150 | 0,0744 |
| Density-only | 0,111 | 1,000 | 0,200 | 60 | 480 | 0 | 1,000 / 1,000 / 1,000 | 0,0791 |

</details>

<details>
<summary>Cỡ 50 · 150 ví bất thường</summary>

| Phương pháp | Precision | Recall | F1 | TP | FP | FN | Recall cụm 6 / 7 / 8 | Runtime (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AntiBenford | 1,000 | 1,000 | 1,000 | 150 | 0 | 0 | 1,000 / 1,000 / 1,000 | 0,0601 |
| HoloScope | 0,245 | 0,520 | 0,333 | 78 | 240 | 72 | 0,500 / 0,540 / 0,520 | 0,1652 |
| EigenSpokes | 0,000 | 0,000 | 0,000 | 0 | 425 | 150 | 0,000 / 0,000 / 0,000 | 0,0176 |
| FlowScope | 0,238 | 1,000 | 0,385 | 150 | 480 | 0 | 1,000 / 1,000 / 1,000 | 0,2109 |
| Benford-only | 1,000 | 0,847 | 0,917 | 127 | 0 | 23 | 0,540 / 1,000 / 1,000 | 0,0870 |
| Density-only | 0,238 | 1,000 | 0,385 | 150 | 480 | 0 | 1,000 / 1,000 / 1,000 | 0,1162 |

</details>

<details>
<summary>Cỡ 80 · 240 ví bất thường</summary>

| Phương pháp | Precision | Recall | F1 | TP | FP | FN | Recall cụm 6 / 7 / 8 | Runtime (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AntiBenford | 1,000 | 1,000 | 1,000 | 240 | 0 | 0 | 1,000 / 1,000 / 1,000 | 0,0693 |
| HoloScope | 0,332 | 0,508 | 0,401 | 122 | 246 | 118 | 0,512 / 0,500 / 0,512 | 0,2527 |
| EigenSpokes | 0,412 | 0,842 | 0,553 | 202 | 288 | 38 | 1,000 / 0,525 / 1,000 | 0,0221 |
| FlowScope | 0,333 | 1,000 | 0,500 | 240 | 480 | 0 | 1,000 / 1,000 / 1,000 | 0,2611 |
| Benford-only | 1,000 | 0,996 | 0,998 | 239 | 0 | 1 | 0,988 / 1,000 / 1,000 | 0,1064 |
| Density-only | 0,333 | 1,000 | 0,500 | 240 | 480 | 0 | 1,000 / 1,000 / 1,000 | 0,1358 |

</details>

<details>
<summary>Cỡ 110 · 330 ví bất thường</summary>

| Phương pháp | Precision | Recall | F1 | TP | FP | FN | Recall cụm 6 / 7 / 8 | Runtime (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AntiBenford | 1,000 | 1,000 | 1,000 | 330 | 0 | 0 | 1,000 / 1,000 / 1,000 | 0,0838 |
| HoloScope | 0,408 | 0,515 | 0,455 | 170 | 247 | 160 | 0,518 / 0,518 / 0,509 | 0,3877 |
| EigenSpokes | 0,965 | 1,000 | 0,982 | 330 | 12 | 0 | 1,000 / 1,000 / 1,000 | 0,0272 |
| FlowScope | 0,407 | 1,000 | 0,579 | 330 | 480 | 0 | 1,000 / 1,000 / 1,000 | 0,3471 |
| Benford-only | 0,997 | 1,000 | 0,998 | 330 | 1 | 0 | 1,000 / 1,000 / 1,000 | 0,1206 |
| Density-only | 0,407 | 1,000 | 0,579 | 330 | 480 | 0 | 1,000 / 1,000 / 1,000 | 0,1724 |

</details>

### Kiểm thử giao dịch đồng giá hợp lệ

Mọi ví trong hai bộ này đều hợp lệ. Tỷ lệ cảnh báo nhầm bằng số ví bị cảnh báo chia cho tổng số ví. Bài kiểm thử đạt khi số cảnh báo bằng 0. Cả sáu phương pháp đều có cảnh báo ở hai bộ trong cấu hình chính.

| Phương pháp | Tiệm phở · FP / tổng ví | Tỷ lệ | Chuỗi cửa hàng · FP / tổng ví | Tỷ lệ |
| --- | ---: | ---: | ---: | ---: |
| AntiBenford | 485/801 | 60,55% | 491/820 | 59,88% |
| HoloScope | 702/801 | 87,64% | 722/820 | 88,05% |
| EigenSpokes | 340/801 | 42,45% | 548/820 | 66,83% |
| FlowScope | 801/801 | 100,00% | 820/820 | 100,00% |
| Benford-only | 1/801 | 0,12% | 20/820 | 2,44% |
| Density-only | 801/801 | 100,00% | 820/820 | 100,00% |

### Ethereum dùng chung

Bộ `ethereum_clean` có 1.697.301 giao dịch và 76.873 ví. Bảng ghi số ví duy nhất được đưa vào danh sách cảnh báo. Việc đo F1 hoặc tỷ lệ cảnh báo nhầm trên Ethereum cần nhãn đối chứng.

| Phương pháp | Số ví được cảnh báo | Runtime (s) | Chữ số đầu |
| --- | ---: | ---: | --- |
| AntiBenford | 148 | 9,94 | [Biểu đồ](antibenford/ethereum_clean/digit_distribution.png) |
| HoloScope | 509 | 13,98 | [Biểu đồ](holoscope/ethereum_clean/digit_distribution.png) |
| EigenSpokes | 65 | 9,22 | [Biểu đồ](eigenspokes/ethereum_clean/digit_distribution.png) |
| FlowScope | 38 | 40,57 | [Biểu đồ](flowscope/ethereum_clean/digit_distribution.png) |
| Benford-only | 4.984 | 10,75 | [Biểu đồ](benford_only/ethereum_clean/digit_distribution.png) |
| Density-only | 11 | 354,00 | [Biểu đồ](density_only/ethereum_clean/digit_distribution.png) |

HoloScope, EigenSpokes và FlowScope được chạy lại bằng spartan2 release 0.1.3-post4 với mặc định như paper: HoloScope lấy mọi cột có điểm khác 0 (`--cols nnz`), EigenSpokes dùng k = 10 trên ma trận gửi × nhận và chỉ trả ví gửi. Lần chạy trước dùng `--cols level` cho HoloScope và cấu hình EigenSpokes khác, nên số ví cảnh báo khác bảng cũ.

### Ablation và phạm vi so sánh

Mỗi bản ablation gồm bốn phương pháp, hai chế độ có và không có ngưỡng lọc, trên cả bảy bộ dữ liệu. Bản đa đồ thị giữ từng giao dịch khi peeling. Bản đồ thị đơn gộp cạnh theo cặp ví nhưng vẫn tính chữ số đầu theo từng giao dịch. [Bảng đa đồ thị](ablation_study/tables/ablation_table.md) · [Bảng đồ thị đơn](ablation_study_simple/tables/ablation_table.md) · [Biểu đồ ablation](ablation_study/figures/f1_vs_size.png)

Mỗi cỡ synthetic dùng một seed, nên bảng cho một kết quả ở mỗi cỡ và chưa đo được độ dao động giữa các đồ thị sinh khác nhau. Các phương pháp chạy với quy tắc cảnh báo riêng, ví dụ giới hạn cụm và ngưỡng Bonferroni. Ablation có phép so sánh AntiBenford với Benford-only trên cùng số ví được chọn để xem tác động của cấu trúc cạnh. [Cấu hình sinh dữ liệu](../AntiBenford_Data_Handoff_v2/metadata/) · [So sánh cùng ngân sách cảnh báo](experiment_analysis.md#1-cỡ-cụm-quyết-định-khả-năng-phát-hiện)

## Dữ liệu Ethereum bổ sung

| Dữ liệu theo bộ lọc notebook | Giao dịch | Ví |
| --- | ---: | ---: |
| ETH-Jan-2018 | 4.279.799 | 1.761.571 |
| 01–07/01/2019 | 1.438.641 | 779.237 |
| ETH-Jan-2019 | 6.128.061 | 2.199.347 |

Hai tháng khớp số ví và giao dịch trong Bảng 1. Tuần đầu tháng 1/2019 khớp quy mô của mốc một tuần. Tệp tháng 1/2019 và cả năm đồ thị mở rộng đến từ Drive của tác giả. Các tệp của Drive đã được kiểm tra kích thước và lưu SHA-256. Bản giao dịch ba cột giữ chiều và địa chỉ ví, bỏ giao dịch tự chuyển và chuyển giá trị theo quy tắc 18 chữ số thập phân trong notebook. [Danh mục nguồn và SHA-256](upstream_1057e46/datasets/downloads.json) · [Drive của tác giả](https://drive.google.com/drive/folders/1NKjzJS7w1dDqvwMm-lQcP3ryf3X8AfGx) · [Paper](https://arxiv.org/abs/2205.13426)

## So sánh trên giao dịch Ethereum gốc

Đã chạy đủ 18 tổ hợp gồm 6 phương pháp trên 3 bộ dữ liệu giao dịch bổ sung. Bảng ghi số ví được cảnh báo. Tệp CSV ghi thêm quy mô đầu vào và runtime từng lượt. [Kết quả Ethereum bổ sung](ethereum_expanded_comparison.csv)

| Phương pháp | ETH-Jan-2018 | Tuần đầu tháng 1/2019 | ETH-Jan-2019 |
| --- | ---: | ---: | ---: |
| AntiBenford | 180 | 31 | 93 |
| HoloScope | 119 | 9 | 2.406 |
| EigenSpokes | 37 | 245 | 71 |
| FlowScope | 1.761.571 | 48 | 29 |
| Benford-only | 6.207 | 6.370 | 30.710 |
| Density-only | 13 | 11 | 16 |

FlowScope cảnh báo toàn bộ ví trên bộ ETH-Jan-2018 với đầu vào và tham số đã dùng. Ba đối thủ dùng cùng bản chạy lại bằng spartan2 release 0.1.3-post4 như mục trên. Runtime trong CSV của tuần và tháng 1/2019 đo với BLAS đa luồng, của tháng 1/2018 đo một luồng. Ethereum thiếu nhãn đối chứng để tính Precision, Recall và F1.

## Mở rộng trên năm đồ thị 2019

Đo một lần peeling để tìm một cụm trên mỗi đồ thị đã gán trọng số. Cài đặt C++ dùng danh sách kề liên tục và hàng đợi ưu tiên theo chỉ mục với thứ tự gỡ nút theo bậc có trọng số rồi ID nút. Cụm đầu ra khớp từng ID với solver tham chiếu ở ba mốc một tuần, một tháng và ba tháng. Runtime dưới đây chỉ tính bước peeling, theo số đo trên máy cục bộ. [Số đo và biểu đồ](upstream_1057e46/scalability/runtime.png) · [Mã solver](upstream_1057e46/scalability/peel_indexed.cpp)

| Khoảng | Số ví | Cạnh vô hướng sau làm sạch | Peeling (giây) | Số ví trong cụm |
| --- | ---: | ---: | ---: | ---: |
| 1 tuần | 779.237 | 1.007.576 | 0,31 | 46 |
| 1 tháng | 2.199.347 | 3.281.213 | 1,83 | 83 |
| 3 tháng | 2.877.055 | 8.504.997 | 3,32 | 140 |
| 6 tháng | 5.018.047 | 21.572.147 | 11,34 | 119 |
| 1 năm | 6.820.719 | 38.007.555 | 38,08 | 170 |

Bỏ cạnh tự nối trên mốc ba tháng, sáu tháng và một năm. Mạng một năm có thêm 909.575 dòng trùng cặp ví khi bỏ chiều. Các dòng này được gộp bằng tổng trọng số để giữ tổng khối lượng cạnh. Solver dùng tổng bậc 64 bit. Số cạnh của mốc một tuần và một tháng theo header đồ thị vô hướng tải về. [Thống kê chuẩn hóa mạng một năm](upstream_1057e46/scalability/1year/normalized_input.json)

## Tái hiện notebook Ethereum

Mỗi tháng đã có đầu ra năm cụm từ bộ lọc và cách tính điểm của notebook tương ứng. Run 2018 dùng Pearson χ². Run 2019 dùng KL divergence để gán trọng số và dùng Pearson χ² để mô tả cụm sau khi tìm. Ở run 2019, bốn cụm hoàn thành trong lượt kiểm chứng bằng solver BBST khớp từng ID với solver dùng hàng đợi ưu tiên theo chỉ mục. [Báo cáo ETH-Jan-2018](upstream_1057e46/eth_jan2018/report.md) · [Thống kê ETH-Jan-2019](upstream_1057e46/eth_jan2019/summary.json) · [Biểu đồ ETH-Jan-2019](upstream_1057e46/eth_jan2019/digit_distribution.png)

Kết quả C++ trên cả hai tháng khác thứ hạng và thống kê cụm so với Bảng 2. Ví dụ cụm đầu ETH-Jan-2019 có 91 ví, Ψ bằng 1.410,68. Bảng 2 báo Ψ bằng 1.588 cho cụm đầu. Số ví, số giao dịch và χ² toàn mạng sau tiền xử lý khớp đầu ra notebook.

## Mục thiếu đầu vào

- Với các mốc 3, 6 và 12 tháng, chưa tìm được bản ghi giao dịch gốc khớp dữ liệu paper. Bộ tác giả công bố chỉ có các cặp nút và trọng số sau tiền xử lý. Những tệp này thiếu chiều giao dịch, số lượt và giá trị giao dịch gốc cần cho HoloScope, EigenSpokes và FlowScope trong Hình 5(b). Lệnh kiểm tra BigQuery dừng ở bước xác thực vì phiên đăng nhập đã hết hạn. [Bộ dữ liệu mở rộng của tác giả](https://drive.google.com/drive/folders/1Qo-gL1Qn031qGOnj0icWSqtTXxOk4lkl) · [Dataset Ethereum trên BigQuery](https://docs.cloud.google.com/blockchain-analytics/docs/dataset-ethereum)
- Trên ETH-Jan-2019, đồ thị một tháng công bố khớp các cặp ví của notebook nhưng có 3.230.268 cạnh khác trọng số. Lượt tái hiện notebook dùng trọng số KL tính lại từ giao dịch gốc. [Đối chiếu trọng số](upstream_1057e46/eth_jan2019/raw_validation.json)

## Cấu hình chạy và kiểm chứng

- Phiên bản dùng cho benchmark là AntiBenford `72db7e5`, baseline `97fdf50` và ablation `4adf660`. Baseline giữ ba cụm và seed 0. AntiBenford dùng hệ số hậu kiểm 2 và tối đa năm cụm trên Ethereum. Benford-only xuất thứ hạng từng ví theo ngưỡng Bonferroni. [Mã baseline](https://github.com/fucsdeptrai/antibenford-methods/tree/97fdf50a65c302ea5cd40c487ffe9858df40d240/AntiBenford_Data_Handoff_v2/methods) · [Mã ablation](https://github.com/fucsdeptrai/antibenford-methods/tree/4adf660063d6a7f8c2eaa9395439bf22a9bdc070)
- Các lượt ablation Ethereum dùng phiên bản rút gọn thao tác trên heap và kiểm chứng cùng thứ hạng trên các đầu ra đối chiếu. Phần mở rộng có thêm phép tính Pearson theo lô, mã hóa ID ví, lưu trữ ma trận CSR cho FlowScope và cập nhật các cột bị ảnh hưởng trong bước shaving của HoloScope để giảm chi phí trên dữ liệu gốc. Các phiên bản tối ưu đã được đối chiếu ID và thứ hạng với kết quả trên bảy bộ benchmark. Điểm FlowScope có thể khác ở chữ số cuối do thứ tự cộng số thực. [Patch và log](benchmark_logs/)
- Validator của bộ bàn giao và 6 unit test AntiBenford đều qua. Kiểm tra dự đoán xác nhận ID thuộc bộ đầu vào và mỗi ID chỉ xuất hiện một lần. Runtime lấy trực tiếp từ JSON hoặc log chạy trên macOS arm64. Thời gian có thể chịu ảnh hưởng của các tiến trình chạy đồng thời.
