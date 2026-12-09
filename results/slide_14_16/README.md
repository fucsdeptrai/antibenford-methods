# Kết quả thực nghiệm cho Slide 14–16

Dùng bộ Synthetic hiện có với 9 cụm tổng cộng, gồm 6 cụm thường và 3 cụm bất thường. Các hình được xuất PNG 320 DPI trên nền trắng. [Báo cáo thực nghiệm đầy đủ](../experiment_report.md) · [Cấu hình Synthetic](../../AntiBenford_Data_Handoff_v2/metadata/synthetic_size20.json)

| Slide gợi ý | Nội dung |
| --- | --- |
| 14 · Synthetic | [F1 của 5 phương pháp](#f1-trên-synthetic) |
| 15 · Ethereum | [Quy mô dữ liệu và Top-5 theo tháng](ethereum_tables.md) · [Topology Top-1](#topology-cụm-top-1-trên-eth-jan-2019) |
| 16 · Runtime và Ablation | [Thời gian chạy](#thời-gian-chạy) · [Bảng Ablation rút gọn](ablation_table.md) · [Ba hình Ablation](#ablation-trên-đồ-thị-đơn) |

## F1 trên Synthetic

![Biểu đồ đường F1 trên bốn cỡ Synthetic của AntiBenford, Fraudar, HoloScope, EigenSpokes và FlowScope](synthetic_f1_comparison.png)

- AntiBenford đạt F1 = 1,000 ở cỡ 50, 80 và 110. Ở cỡ 20, hậu kiểm loại ứng viên và cả 60 nút bất thường đều bị bỏ sót.
- Fraudar và FlowScope trùng F1 ở cả bốn mốc do cùng cảnh báo toàn bộ nút trong các lượt này. F1 của hai phương pháp tăng khi số nút bất thường tăng.
- Mỗi cỡ chỉ có một seed, nên kết quả mô tả thiết lập đã chạy.

[Nguồn 20 điểm F1](../benchmark_comparison.csv) · [Giải thích chi tiết](../experiment_report.md#synthetic-có-nhãn)

## Thời gian chạy

![Biểu đồ cột runtime 5 phương pháp ở bốn cỡ Synthetic, một tuần và một tháng Ethereum](runtime_comparison.png)

- Trên hai bộ Ethereum, AntiBenford mất 168,77 giây ở mốc tuần và 627,35 giây ở mốc tháng. EigenSpokes có thời gian thấp nhất trong các lượt đã đo, lần lượt 6,56 và 15,36 giây.
- Trục dọc theo log cơ số 10. Các cột lấy từ trường runtime của từng lượt benchmark trên máy nhóm. Số đo chịu ảnh hưởng của cấu hình thuật toán và tiến trình chạy đồng thời.

[Runtime Synthetic](../benchmark_comparison.csv) · [Runtime Ethereum](../ethereum_expanded_comparison.csv) · [Cấu hình đo](../experiment_report.md#cấu-hình-chạy-và-kiểm-chứng)

## Ablation trên đồ thị đơn

Ba hình dùng chế độ có ngưỡng. Thuật toán peeling dùng một cạnh cho mỗi cặp ví, còn phân phối chữ số vẫn đếm theo từng giao dịch. [Bảng Markdown rút gọn](ablation_table.md)

### F1 sau khi áp ngưỡng

![F1 theo cỡ cụm trong ablation đồ thị đơn có ngưỡng](f1_vs_size.png)

- AB và AB-thm2 cho cùng F1 ở cả bốn mốc, lần lượt 0,000 / 1,000 / 1,000 / 1,000.
- Benford-only tìm đúng 4/60 nút ở cỡ 20, đạt F1 = 0,125. Density-only có ngưỡng bỏ sót toàn bộ nút bất thường ở bốn cỡ.

[Nguồn điểm Ablation](../ablation_study_simple/raw_runs.csv)

### Cảnh báo nhầm trên giao dịch đồng giá

![Số ví hợp lệ bị cảnh báo trên hai bộ đồng giá](negative_alerts.png)

- Bộ lọc bậc của AB-thm2 loại cả 12 cảnh báo ở kịch bản tiệm phở so với AB.
- Trong kịch bản chuỗi đồng giá, AB, AB-thm2 và Benford-only đều cảnh báo 20/820 ví hợp lệ, tương đương 2,44%.

[Nguồn số cảnh báo](../ablation_study_simple/raw_runs.csv)

### Phân phối chữ số đầu trên Ethereum

![Phân phối chữ số đầu theo Benford, toàn mạng và các tập cảnh báo của ablation](digit_distribution.png)

- Chữ số 4 chiếm 52,37% giao dịch nội bộ trong ba cụm AB gộp lại, so với 9,84% trên toàn mạng và 9,69% theo Benford.
- Histogram của từng phương pháp dùng các giao dịch nội bộ thuộc tập cảnh báo tương ứng. AB-thm2 có 0 ví được cảnh báo nên tập giao dịch để vẽ rỗng.
- **Vì sao AB-thm2 rỗng?** Trên đồ thị đơn, bậc trung bình của ba cụm trước lọc là 7,875 ở cụm 1, 2,500 ở cụm 2 và 8,286 ở cụm 3. Các giá trị được tính từ hai lần số cặp ví duy nhất chia cho số ví. Cả ba đều dưới ngưỡng ln(76.873) ≈ 11,25, nên file predictions.csv chỉ còn hàng tiêu đề.

[Histogram toàn mạng](../ablation_study_simple/digit_counts.csv) · [AB sau lọc](../ablation_study_simple/AB/thresholded/ethereum_clean/metrics.json) · [AB-thm2 trước lọc](../ablation_study_simple/AB-thm2/raw/ethereum_clean/metrics.json) · [AB-thm2 sau lọc](../ablation_study_simple/AB-thm2/thresholded/ethereum_clean/metrics.json)

## Topology cụm Top-1 trên ETH-Jan-2019

![Đồ thị 6 ví và 9 cạnh có hướng trong cụm Top-1 trên ETH tháng 1/2019](ethereum_top1_topology.png)

- Cụm gồm 6 ví, 9 cặp gửi → nhận và 192.776 giao dịch nội bộ. Nhãn trên cạnh là số giao dịch. Độ dày cạnh tăng theo log số giao dịch.
- Trong cụm, ví A gửi tới bốn ví trung gian và tới B. Cả bốn ví trung gian đều có giao dịch gửi tới B. Đồ thị có hướng và không có chu trình.
- Sơ đồ thể hiện cấu trúc luồng trong dữ liệu. Việc xác minh hành vi gian lận cần thêm nhãn hoặc bằng chứng ngoài đồ thị.

[Danh sách ví theo hạng](../antibenford/eth_jan2019/predictions.csv) · [Thống kê cụm](../antibenford/eth_jan2019/run_summary.json) · [Nguồn giao dịch](../upstream_1057e46/datasets/eth_jan2019.json)
