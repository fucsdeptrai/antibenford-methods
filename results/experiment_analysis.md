# Các pattern chính trong thực nghiệm AntiBenford

AntiBenford tìm đúng cả ba cụm cài sẵn ở các cỡ 50, 80 và 110. Cụm cỡ 20 bị bỏ sót và giao dịch đồng giá hợp lệ vẫn tạo nhiều cảnh báo. Trên Ethereum, cách đếm cạnh và ngưỡng lọc ảnh hưởng mạnh đến ví được chọn. [Bảng benchmark](benchmark_comparison.csv) · [Báo cáo thực nghiệm](experiment_report.md)

## 1. Cỡ cụm quyết định khả năng phát hiện

| Kích cỡ mỗi cụm | Số ví bất thường | F1 AntiBenford | F1 Benford-only | Số ví bất thường AntiBenford tìm được |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 60 | 0,000 | 0,125 | 0 |
| 50 | 150 | 1,000 | 0,917 | 150 |
| 80 | 240 | 1,000 | 0,998 | 240 |
| 110 | 330 | 1,000 | 0,998 | 330 |

- Ở cỡ 20, peeling chọn một ứng viên gồm 527 trên 540 ví. Ψ của ứng viên chỉ khoảng 1,07 lần Ψ toàn mạng, dưới cả ba hệ số hậu kiểm đã thử. Cụm nhỏ bị hòa vào một ứng viên lớn ngay từ bước tìm cụm. Benford-only tìm được 4 trên 60 ví ở cỡ này và không thêm cảnh báo nhầm. [Ứng viên cỡ 20](antibenford/synthetic_size20/run_summary.json) · [Chỉ số Benford-only](benford_only/synthetic_size20/metrics.json)
- Tính trung bình đều trên bốn kích cỡ, F1 của Benford-only là 0,760 và AntiBenford là 0,750. Với cùng ngân sách cảnh báo trong ablation chưa áp ngưỡng, thêm thông tin cạnh nâng F1 từ 0,980 lên 1,000 ở cỡ 50. Hai phương pháp cùng đạt 1,000 ở cỡ 80 và 110. Hiệu quả gia tăng quan sát được của cấu trúc cạnh tập trung ở cỡ 50 trong phép so sánh này. [Bảng benchmark](benchmark_comparison.csv) · [Ablation đa đồ thị](ablation_study/tables/ablation_table.md)
- Fraudar, FlowScope và Density-only ở cấu hình chính cảnh báo toàn bộ đồ thị trên cả bốn bộ synthetic. F1 tăng từ 0,200 lên 0,579 theo tỷ lệ ví bất thường dù cả ba phương pháp đều cảnh báo nhầm cùng 480 ví nền trên mỗi bộ. Cần đọc Precision và số cảnh báo nhầm cùng Recall khi so sánh. [Chỉ số theo phương pháp](benchmark_comparison.csv)

Mỗi kích cỡ có một đồ thị sinh từ một seed. Kết quả cho thấy điểm yếu ở cỡ 20 trong thiết lập hiện tại. Muốn ước lượng ngưỡng phát hiện cần lặp qua nhiều seed và thay đổi mật độ cạnh giữa các cụm. [Cấu hình sinh dữ liệu](../AntiBenford_Data_Handoff_v2/metadata/)

## 2. Giao dịch đồng giá tạo tín hiệu mạnh dù hợp lệ

| Cấu hình | Ví bị cảnh báo nhầm ở bài tiệm phở | Ví bị cảnh báo nhầm ở bài chuỗi cửa hàng |
| --- | ---: | ---: |
| AntiBenford benchmark chính | 485/801 | 491/820 |
| Benford-only benchmark chính | 1/801 | 20/820 |
| AntiBenford có ngưỡng trong ablation | 12/801 | 20/820 |
| AntiBenford có thêm ngưỡng bậc trong ablation | 0/801 | 20/820 |

- Ba hệ số hậu kiểm 1,5, 2 và 3 cho cùng danh sách dự đoán trên cả sáu bộ có nhãn. Việc chỉnh riêng hệ số trong khoảng đã thử chưa làm giảm 60,55% và 59,88% cảnh báo nhầm ở hai bài đồng giá. [Kết quả độ nhạy](antibenford/report.md)
- Sau khi thêm ngưỡng bậc, bài tiệm phở đạt 0 cảnh báo. Trong bài chuỗi cửa hàng, cả 20 ví bị cảnh báo đều là cửa hàng của chuỗi. Ngưỡng này thu hẹp mạnh tập cảnh báo trong hai bài, còn mẫu nhiều cửa hàng giao dịch đều một giá vẫn qua bộ lọc. [Ablation đa đồ thị](ablation_study/tables/ablation_table.md) · [Nhãn chuỗi cửa hàng](../AntiBenford_Data_Handoff_v2/labels/fixed_price_chain_labels.csv)
- Density-only có ngưỡng trên đồ thị đơn cho 0 cảnh báo ở cả hai bài đồng giá, đồng thời F1 bằng 0 trên cả bốn bộ synthetic. Thước đo fixed-price cần đi cùng khả năng giữ lại cụm đã biết. [Ablation đồ thị đơn](ablation_study_simple/tables/ablation_table.md)

## 3. Cách biểu diễn giao dịch đổi cụm trên Ethereum

- Với cùng `ethereum_clean` và giới hạn ba cụm, AntiBenford trong ablation có ngưỡng trả về 4 ví khi mỗi giao dịch là một cạnh và 41 ví khi peeling trên cặp ví duy nhất. Hai cụm ở bản đếm giao dịch đều chỉ có hai ví, với 10.765 và 14.709 giao dịch nội bộ. Khi thêm điều kiện bậc trung bình ít nhất `ln(n)`, bản đếm giao dịch giữ hai cụm này còn bản đếm cặp ví trả về 0. Bậc theo số lượt chuyển và theo số đối tác đo hai đặc điểm khác nhau. [Chỉ số đa đồ thị](ablation_study/AB/thresholded/ethereum_clean/metrics.json) · [Chỉ số đồ thị đơn](ablation_study_simple/AB/thresholded/ethereum_clean/metrics.json) · [Sau ngưỡng bậc](ablation_study_simple/AB-thm2/thresholded/ethereum_clean/metrics.json)
- Ở benchmark chính, AntiBenford cảnh báo 148 ví trên `ethereum_clean`. Benford-only cảnh báo 4.984 ví và trùng 131 trong 148 ví AntiBenford. Trên toàn tháng 1/2019, cả 93 ví AntiBenford đều nằm trong 30.710 ví Benford-only. Vai trò thể hiện rõ của AntiBenford trong hai lượt này là gom và thu hẹp tập ứng viên cho người phân tích. [Kết quả Ethereum bổ sung](ethereum_expanded_comparison.csv) · [Dự đoán AntiBenford](antibenford/) · [Dự đoán Benford-only](benford_only/)
- Tuần đầu tháng 1/2019 có 31 ví AntiBenford phát hiện. Trong đó 28 ví vẫn xuất hiện trong 93 ví của cả tháng, với Jaccard khoảng 0,29. Độ trùng thay đổi theo mẫu số: đa số ví của tuần được giữ, còn danh sách cả tháng có thêm 65 ví. [Dự đoán tuần đầu](antibenford/eth_jan2019_week/predictions.csv) · [Dự đoán toàn tháng](antibenford/eth_jan2019/predictions.csv)

Các mạng Ethereum thiếu nhãn gian lận để chấm độ chính xác. Số ví được cảnh báo, độ trùng và phân phối chữ số mô tả hành vi của từng phương pháp. Chẳng hạn FlowScope trả về toàn bộ 1.761.571 ví ở ETH-Jan-2018 và 29 ví ở ETH-Jan-2019 với cấu hình đã dùng. [Bảng Ethereum bổ sung](ethereum_expanded_comparison.csv)

## 4. Đọc runtime và kết quả tái hiện theo đúng phạm vi

- Solver C++ chạy một lần peeling trên đồ thị đã gán trọng số. Từ khoảng 1 triệu đến 38 triệu cạnh, thời gian peeling tăng từ 0,31 lên 38,08 giây. Ở mốc một năm, bước đọc và khởi tạo tốn thêm 31,88 giây, chưa tính chuẩn hóa đầu vào. Năm điểm đo của một máy mô tả khả năng chạy thực tế trong thiết lập này. [Số đo mở rộng](upstream_1057e46/scalability/results.csv) · [Biểu đồ runtime](upstream_1057e46/scalability/runtime.png)
- Lượt tái hiện ETH-Jan-2019 khớp số giao dịch, số ví và χ² toàn mạng với đầu ra notebook. Cụm hạng 1 có Ψ khoảng 1.410,68, so với 1.588 trong Bảng 2 của paper. Edgelist một tháng công bố cũng khác trọng số ở 3.230.268 cạnh so với công thức KL tính lại từ notebook. Báo cáo ghi rõ nguồn trọng số cho từng lượt. [Đối chiếu trọng số](upstream_1057e46/eth_jan2019/raw_validation.json) · [Thống kê cụm tái hiện](upstream_1057e46/eth_jan2019/summary.json) · [Paper](https://arxiv.org/abs/2205.13426)
- Ba mốc 3, 6 và 12 tháng có số đo solver AntiBenford. So sánh thời gian với HoloScope, EigenSpokes và FlowScope ở các mốc đó còn thiếu dữ liệu giao dịch thô có chiều, số lượt và giá trị gốc. [Nguồn dữ liệu mở rộng](https://drive.google.com/drive/folders/1Qo-gL1Qn031qGOnj0icWSqtTXxOk4lkl) · [Ghi chú phạm vi](experiment_report.md#mục-thiếu-đầu-vào)

## Cách đọc bản lưu trên GitHub

Bản lưu gồm bảng chỉ số, dự đoán, biểu đồ, log và mã phục vụ đối chiếu. Dự đoán FlowScope trên ETH-Jan-2018 được nén gzip để tải về. Dữ liệu đầu vào lớn có thể lấy lại từ nguồn của tác giả và đối chiếu SHA-256. [Kết quả FlowScope ETH-Jan-2018](flowscope/eth_jan2018/) · [Nguồn và checksum ETH-Jan-2018](upstream_1057e46/datasets/eth_jan2018.json) · [Tệp gốc ETH-Jan-2018](https://drive.google.com/file/d/1WcOH8PGuWR1YBhVqF69BCCjZwkELwGgm/view) · [Danh mục các tệp còn lại](upstream_1057e46/datasets/downloads.json)
