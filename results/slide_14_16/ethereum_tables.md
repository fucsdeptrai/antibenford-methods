# Bảng Ethereum

## 1. Quy mô bốn tập Ethereum

| Bộ dữ liệu | Số ví | Số cạnh có hướng | Số giao dịch |
| --- | ---: | ---: | ---: |
| `ethereum_clean` | 76.873 | 574.820 | 1.697.301 |
| `eth_jan2018` | 1.761.571 | 2.749.707 | 4.279.799 |
| `eth_jan2019` | 2.199.347 | 3.331.594 | 6.128.061 |
| `eth_jan2019_week` | 779.237 | 1.016.481 | 1.438.641 |

- Một cạnh có hướng là một cặp gửi → nhận duy nhất. Nhiều giao dịch trên cùng một cặp vẫn được đếm riêng ở cột số giao dịch.
- Ba tập theo thời gian dùng bản xuất của tác giả. Bước chuẩn bị bỏ giao dịch có giá trị dưới 1 đơn vị sau quy đổi 18 chữ số thập phân và bỏ tự chuyển. Cả ba số đếm của mỗi tập khớp Bảng 1 trong paper.
- Bộ dùng chung có 76.873 ví. Số tiền nhỏ nhất trong CSV đã làm sạch là 1. Quy trình tái tạo bộ này từ dữ liệu gốc chưa được xác minh.

[CSV dùng chung](../../data/ethereum_clean.csv) · [Tiền xử lý ba tập theo thời gian](../upstream_1057e46/datasets/prepare_eth_month.py) · [Paper, Mục 4.1](https://arxiv.org/html/2205.13426#S4.SS1)

## 2. Top-5 cụm AntiBenford theo tháng

Hạng theo thứ tự trích xuất. Trong bảng này, $e(S)$ đếm giao dịch nội bộ với số lần lặp, để cùng quy ước với mật độ ở Bảng 2 của paper. 🟨 đánh dấu ô $\psi(S)>e(S)/|S|$.

| Tập dữ liệu | Chỉ số | Hạng 1 | Hạng 2 | Hạng 3 | Hạng 4 | Hạng 5 | Toàn mạng |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ETH-Jan-2018 | $\chi^2(S)$ | 32,45 | 42.518,91 | 7,37 | 8,62 | 906,97 | 160.315,89 |
|  | $\psi(S)=\chi^2(S)/\lvert S\rvert$ | 🟨 **4,636** | 🟨 **14.172,969** | 🟨 **1,473** | 🟨 **1,724** | 5,669 | 0,091 |
|  | $e(S)/\lvert S\rvert$ | 0,714 | 5.889,000 | 0,800 | 1,400 | 13,256 | 2,430 |
| ETH-Jan-2019 | $\chi^2(S)$ | 379.233,51 | 33,07 | 135.161,16 | 20,36 | 17.790,31 | 291.722,42 |
|  | $\psi(S)=\chi^2(S)/\lvert S\rvert$ | 🟨 **63.205,585** | 🟨 **4,724** | 🟨 **6.436,246** | 2,545 | 🟨 **348,830** | 0,133 |
|  | $e(S)/\lvert S\rvert$ | 32.129,333 | 1,143 | 701,476 | 6,625 | 269,549 | 2,786 |

- Tháng 1/2018 có bốn cụm vượt tiêu chí tô màu, ở hạng 1–4. Hạng 1 chỉ có 5 giao dịch nội bộ, nên cần thận trọng khi diễn giải độ lệch.
- Tháng 1/2019 có bốn cụm vượt tiêu chí, ở hạng 1, 2, 3 và 5. Cụm đầu có 6 ví, 192.776 giao dịch nội bộ và $\psi$ bằng 63.205,585, trong khi $\psi$ toàn mạng là 0,133.
- Đây là kết quả từ runner của nhóm với hậu kiểm $\psi(S)$ vượt hai lần $\psi$ của đồ thị còn lại. Tiêu chí tô màu áp dụng sau khi trích xuất. Ethereum thiếu nhãn gian lận để kiểm chứng từng cụm.

[Kết quả và ID ví tháng 1/2018](../antibenford/eth_jan2018/) · [Kết quả và ID ví tháng 1/2019](../antibenford/eth_jan2019/) · [Paper, Bảng 2](https://arxiv.org/html/2205.13426#S4.T2)
