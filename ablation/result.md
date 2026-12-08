# Kết quả thực nghiệm — Ablation Study AntiBenford

> Theo cấu trúc mục 4 của bài báo *AntiBenford Subgraphs* (Chen & Tsourakakis, KDD'22). Số liệu gốc: `results/tables/`, `results/ethereum*/summary.json`. Phương pháp: `explain.md`.

**Bảng 0. Các phương pháp và quy tắc báo** (chi tiết: `explain.md` mục 5b, 6)

| Phương pháp | Tìm bằng | Chế độ raw | Chế độ thresholded (thr) | Nguồn quy tắc thr |
|---|---|---|---|---|
| **AB** | Benford + mật độ | Top-3 nhóm | Báo nhóm nếu χ²(S) > e(S), tức ψ(S) > e(S)/\|S\|, **và** p < 0.05 | Hệ quả 1 của bài báo; ngưỡng p do nhóm đặt |
| **AB-thm2** | như AB | Giống hệt AB | Như AB, thêm bậc trung bình 2e(S)/\|S\| ≥ ln n | Định lý 2, nhưng **nới hằng số từ > 750 xuống 1** |
| **B-only** | Chỉ Benford (điểm s(u) từng nút) | Top-N nút, N = **bằng kích thước nhóm của AB** (cận trên, hơi ưu ái) | Báo **từng nút** có p(s(u)) < 0.05/n (Bonferroni) | Kiểm định χ² chuẩn |
| **D-only** | Chỉ mật độ (mọi cạnh nặng 1) | Top-3 nhóm | Báo nhóm có mật độ ≥ 2 × mật độ toàn đồ thị | Ngưỡng kinh nghiệm của nhóm |

- **raw** đo khả năng **xếp hạng**: chọn đúng ai. **thr** đo cả **chọn ai** lẫn **chọn bao nhiêu**, giống khi dùng thật.
- Bài báo chạy theo kiểu raw (top-3, mục 4.2). Chế độ thr tương ứng dòng 7–8 của Thuật toán 1 ("nếu không ψ(S) ≫ ψ(V) thì trả về ∅"), nhưng bài báo không định lượng "≫".

---

## 1. Dữ liệu

**Bảng 1. Thống kê dữ liệu**

| Tập | nút | nút bất thường | giao dịch | χ² toàn đồ thị | ψ toàn đồ thị | Nguồn |
|---|---:|---:|---:|---:|---:|---|
| Syn-20 | 540 | 60 | 16 200 | 7.7 | 0.014 | Sinh lại theo mục 4.2 của bài báo |
| Syn-50 | 630 | 150 | 20 347 | 174.9 | 0.278 | 〃 |
| Syn-80 | 720 | 240 | 25 815 | 720.7 | 1.001 | 〃 |
| Syn-110 | 810 | 330 | 33 400 | 2 011.4 | 2.483 | 〃 |
| Fixed-price (phở) | 801 | 0 | 5 850 | 105.1 | 0.131 | Nhóm thêm (kiểm thử âm) |
| Fixed-price chain | 820 | 0 | 5 980 | 276.4 | 0.337 | Nhóm thêm (kiểm thử âm) |
| Ethereum | 76 873 | ? | 1 697 301 | 51 002 | 0.663 | `ethereum_clean.csv` (nhỏ hơn ETH-Jan-18/19 của bài báo) |

Dữ liệu tổng hợp gồm 9 cụm biclique: 6 cụm thường 80 nút và 3 cụm bất thường có chữ số đầu cố định là 1, 2, 3, nối giữa các cụm với p = 0.1. Hai tập kiểm thử âm có toàn bộ nút là âm, nên mọi cảnh báo trên đó đều là báo nhầm. Cột χ² cho thấy cụm bất thường càng lớn thì toàn đồ thị càng lệch Benford. Riêng Syn-20 có χ² chỉ 7.7, chưa đủ ý nghĩa thống kê.

---

## 2. Dữ liệu tổng hợp

![F1 theo kích thước cụm](results/figures/f1_vs_size.png)

**Hình 1. F1 (mức nút) theo kích thước cụm bất thường. Trái: raw. Phải: thresholded.**

**Bảng 2. F1 trên dữ liệu tổng hợp, so với Hình 2 của bài báo**

| Kích thước cụm | AB raw | AB-thm2 raw | B-only raw | D-only raw | AB thr | AB-thm2 thr | B-only thr | D-only thr | *Bài báo: AB* | *Bài báo: HoloScope* |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 20 | 0.202 | 0.202 | 0.202 | 0.200 | 0.000 | 0.000 | 0.125 | 0.000 | *≈ 0.2* | *≈ 0.2* |
| 50 | **1.000** | **1.000** | 0.980 | 0.385 | **1.000** | **1.000** | 0.917 | 0.000 | *1.0* | *≈ 0.38* |
| 80 | **1.000** | **1.000** | **1.000** | 0.500 | **1.000** | **1.000** | 0.998 | 0.000 | *1.0* | *≈ 0.50* |
| 110 | **1.000** | **1.000** | **1.000** | 0.579 | **1.000** | **1.000** | 0.998 | 0.000 | *1.0* | *≈ 0.58* |

Bảng 2 cho thấy AB **tái lập đúng kết quả của bài báo**: F1 = 1.00 khi cụm có từ 50 nút, và khoảng 0.2 với cụm 20 nút. Với cụm 20 nút, chế độ raw trả về 535/540 nút, tức gần cả đồ thị: các cụm thường 80 nút dày hơn nên che khuất cụm nhỏ. Đây là giới hạn của bài toán đồ thị con dày nhất mà bài báo đã nêu. D-only raw cũng luôn trả về toàn đồ thị, nên cho **đúng các giá trị F1 của HoloScope** trong bài báo. F1 của nó tăng chỉ vì tỉ lệ nút bất thường trong đồ thị tăng. Ở chế độ thresholded, D-only luôn bằng 0: nó chỉ báo nhóm có mật độ ≥ 2 lần mật độ toàn đồ thị, mà đồ thị con dày nhất nó tìm được chính là gần cả đồ thị (tỉ lệ mật độ ≈ 1).

*Lưu ý khi đọc Bảng 2:*
- B-only raw được cắt theo đúng kích thước nhóm của AB, nên chỉ đo khả năng xếp hạng và là cận trên của B-only.
- D-only raw tự chọn kích thước (gần cả đồ thị), nên F1 của nó lẫn cả "chọn ai" lẫn "chọn bao nhiêu". F1 thấp không có nghĩa D-only xếp hạng tồi.
- AB-thm2 raw luôn trùng AB raw, vì điều kiện bậc chỉ dùng khi quyết định báo.

**Bảng 3. Recall theo từng cụm (thresholded)**

| Kích thước cụm | Phương pháp | Cụm chữ số 1 | Cụm chữ số 2 | Cụm chữ số 3 | F1 |
|---|---|---:|---:|---:|---:|
| 20 | AB / AB-thm2 | 0.00 | 0.00 | 0.00 | 0.000 |
| 20 | B-only | 0.00 | 0.05 | 0.15 | 0.125 |
| 50 | AB / AB-thm2 | 1.00 | 1.00 | 1.00 | 1.000 |
| 50 | B-only | **0.54** | 1.00 | 1.00 | 0.917 |
| 80 | B-only | 0.99 | 1.00 | 1.00 | 0.998 |
| ≥ 50 | D-only | 0.00 | 0.00 | 0.00 | 0.000 |

B-only hụt chủ yếu ở cụm chữ số 1. Chữ số 1 đã chiếm 30,1% theo Benford, nên χ² của từng nút trong cụm này thấp. AB vẫn bắt đủ cụm này nhờ thành phần mật độ kéo cả cụm liên kết vào. Như vậy **Benford là tín hiệu bắt buộc, còn mật độ giúp bắt cụm lệch yếu.**

![ψ(S) theo mật độ](results/figures/psi_vs_density.png)

**Hình 2. ψ(S) = χ²(S)/|S| theo mật độ e(S)/|S|. Mỗi điểm là một đồ thị con. Đường nét đứt ψ = e/|S| là ngưỡng của Hệ quả 1.**

**Bảng 4. Số đồ thị con thỏa Hệ quả 1 (ψ > e(S)/|S|), chế độ raw**

| Tập | AB | B-only | D-only |
|---|:-:|:-:|:-:|
| Syn-20 | 1/3 | 1/3 | 0/2 |
| Syn-50 | **3/3** | 3/3 | 0/1 |
| Syn-80 | **3/3** | 3/3 | 0/1 |
| Syn-110 | **3/3** | 3/3 | 0/1 |
| Fixed-price (phở) | 1/2 | 1/2 | 0/1 |
| Fixed-price chain | 1/2 | 1/2 | 1/2 |

Với cụm từ 50 nút, mọi đồ thị con do AB và B-only tìm ra đều nằm trên đường chéo (ψ từ 20 đến 200). Đồ thị con của D-only dày tương đương nhưng ψ thấp hơn 1–3 bậc, nên nằm dưới đường. Tiêu chí của Hệ quả 1 vì vậy tách được "lệch Benford" khỏi "chỉ đơn thuần dày". Trên dữ liệu kiểm thử âm, đa số điểm nằm dưới đường. Các ngoại lệ được phân tích ở Bảng 5.

---

## 3. Kiểm thử âm (giao dịch đồng giá hợp pháp)

![Số nút bị cảnh báo](results/figures/negative_alerts.png)

**Hình 3. Số nút bị cảnh báo trên hai tập không có gian lận (0 = đạt).**

**Bảng 5. Kết quả kiểm thử âm (thresholded) và đặc trưng của đồ thị con bị báo**

| Tập | Phương pháp | #cảnh báo | Đạt | \|S\| | e(S)/\|S\| | ψ(S) | Bậc TB | ln n |
|---|---|---:|:-:|---:|---:|---:|---:|---:|
| Phở | AB | 12 | ✘ | 12 | 0.92 | 10.66 | 1.84 | 6.69 |
| Phở | AB-thm2 | 0 | ✔ | – | – | – | – | 6.69 |
| Phở | B-only | 1 | ✘ | 1 | 0 | 0 | – | 6.69 |
| Phở | D-only | 0 | ✔* | – | – | – | – | 6.69 |
| Chuỗi cửa hàng | cả 4 | 20 | ✘ | 20 | 19.00 | 220.96 | 38.0 | 6.71 |

\* D-only đạt chỉ vì ở chế độ thresholded nó không bao giờ báo gì (xem Bảng 2).

Ở chế độ raw, mọi phương pháp đều báo khoảng 490–820 nút vì luôn trả về top-3 (Hình 3, trái). Ở chế độ thresholded, đồ thị con mà AB báo nhầm trên tập phở lệch Benford (ψ > e/|S|) nhưng rất thưa: bậc trung bình 1.84, nhỏ hơn ln n = 6.69. Định lý 2 không đảm bảo kiểm định đáng tin cho đồ thị con thưa như vậy. AB-thm2 thêm điều kiện bậc (bản nới lỏng của Định lý 2, hằng số C = 1) và loại được hết báo nhầm. Điều kiện này được thêm **sau khi** đã thấy kết quả trên tập phở, nên cần kiểm chứng thêm trên dữ liệu khác. Với chuỗi cửa hàng, 20 cửa hàng đồng giá vừa dày, vừa thỏa điều kiện bậc, vừa có ψ rất lớn, nên cả bốn phương pháp đều báo. Đây là giới hạn chung của cách tiếp cận dựa trên Benford: phương pháp phát hiện được độ lệch thống kê nhưng không phân biệt được giao dịch hợp pháp với gian lận.

![Phân phối chữ số đầu](results/figures/digit_hist_grid.png)

**Hình 4. Phân phối chữ số đầu của toàn đồ thị và của tập nút mỗi phương pháp chọn (raw).**

**Bảng 6. Tỉ lệ giao dịch theo chữ số đầu ở tập nút được chọn (raw)**

| Tập | Tập nút | Chữ số 1 | Chữ số 2 | Chữ số 3 | Chữ số 4–9 | Chữ số 5 |
|---|---|---:|---:|---:|---:|---:|
| — | Benford lý thuyết | 30.1% | 17.6% | 12.5% | 39.8% | 7.9% |
| Syn-80 | Toàn đồ thị / D-only | 30.7% | 20.4% | 16.2% | 32.8% | 6.6% |
| Syn-80 | AB / B-only | 32.6% | **30.6%** | **30.4%** | 6.5% | 1.4% |
| Phở | Toàn đồ thị / D-only | 28.2% | 16.8% | 11.3% | 43.7% | 11.3% |
| Phở | AB | 25.0% | 15.9% | 10.8% | 48.3% | 12.4% |
| Phở | B-only | 24.1% | 15.2% | 10.8% | 49.9% | 14.1% |
| Chuỗi cửa hàng | Toàn đồ thị / D-only | 27.7% | 16.8% | 12.1% | 43.4% | 13.6% |
| Chuỗi cửa hàng | AB | 23.4% | 14.7% | 10.9% | 51.0% | **19.1%** |
| Chuỗi cửa hàng | B-only | 22.0% | 14.5% | 11.1% | 52.4% | **22.5%** |

*(Nguồn: `results/digit_counts.csv`.)*

Ở Syn-80, tập do AB và B-only chọn dồn gần hết giao dịch vào chữ số 1–3, đúng các chữ số đã cài. Tập D-only trùng toàn đồ thị nên không mang tín hiệu. Ở hai tập đồng giá, độ lệch nằm ở chữ số 5 (giá 50 000đ và 500 000đ). Độ lệch ở chuỗi cửa hàng đủ mạnh để vượt kiểm định, giải thích 20 cảnh báo trong Bảng 5.

---

## 4. Ethereum

**Bảng 7. Đồ thị con tìm được trên Ethereum (gộp theo cặp ví). Dấu ✔ là ψ > e(S)/|S|, rất đáng ngờ theo Hệ quả 1 (tương ứng Bảng 2 của bài báo).**

| Phương pháp | Đồ thị con | \|S\| | #giao dịch | χ² | ψ | e(S)/\|S\| | Hệ quả 1 |
|---|---|---:|---:|---:|---:|---:|:-:|
| AB | 1st | 16 | 18 476 | 103 867 | 6 491.7 | 1 154.8 | ✔ |
| AB | 2nd | 4 | 24 011 | 59 081 | 14 770.3 | 6 002.8 | ✔ |
| AB | 3rd | 21 | 10 351 | 35 609 | 1 695.7 | 492.9 | ✔ |
| D-only | 1st | 177 | 22 434 | 2 605 | 14.7 | 126.8 | ✘ |
| D-only | 2nd | 249 | 67 975 | 3 048 | 12.2 | 273.0 | ✘ |
| D-only | 3rd | 708 | 16 005 | 1 005 | 1.4 | 22.6 | ✘ |
| B-only | thresholded | 4 984 | 658 079 | 34 101 | 6.8 | 132.0 | ✘ |
| — | **toàn mạng** | 76 873 | 1 697 301 | 51 002 | **0.66** | 22.1 | |
| *Bài báo* | *ETH-Jan-18, toàn mạng* | | | *1.6e5* | *0.09* | *2.43* | |
| *Bài báo* | *ETH-Jan-19, toàn mạng* | | | *2.92e5* | *0.004* | *2.79* | |

Ba đồ thị con của AB có ψ lớn hơn ψ của toàn mạng 3–4 bậc và đều thỏa Hệ quả 1, giống kết quả trong Bảng 2 của bài báo. Đồ thị con của D-only lớn hơn nhưng có ψ thấp hơn mật độ, tức chỉ là các nhóm ví giao dịch nhiều. B-only báo 4 984 ví với ψ chỉ 6.8: tín hiệu bị pha loãng và danh sách quá dài để điều tra. Toàn mạng của nhóm lệch Benford mạnh hơn dữ liệu của bài báo (ψ = 0.66 so với 0.09 và 0.004), do nhiều giao dịch có số tiền tròn.

![Ethereum, gộp theo cặp ví](results/figures/digit_hist_ethereum_simple.png)

**Hình 5. Phân phối chữ số đầu: toàn mạng Ethereum và tập ví mỗi phương pháp cảnh báo (tương ứng Hình 4 của bài báo).**

Toàn mạng, tập D-only và tập B-only đều gần Benford. Tập AB thì có 52% giao dịch bắt đầu bằng chữ số 4, 15% bằng chữ số 5, và gần như không có chữ số 3, 6, 7, 9. Bài báo quan sát hiện tượng tương tự: một nửa giao dịch bắt đầu bằng 5 (Jan-18), hoặc tập trung ở chữ số 3–4 (Jan-19).

![Ethereum, không gộp](results/figures/digit_hist_ethereum.png)

**Hình 6. Như Hình 5 nhưng không gộp theo cặp ví.**

Khi không gộp, mỗi giao dịch là một cạnh riêng. AB khi đó chỉ trả về các cặp 2 ví giao dịch qua lại hàng nghìn lần (|S| = 2, mật độ 5 000–17 000), không có cấu trúc nhóm. Vì vậy trên Ethereum nên dùng đồ thị gộp theo cặp ví.

**Bảng 8. Cấu trúc ba đồ thị con của AB trên Ethereum (gộp theo cặp ví)**

| Đồ thị con | \|S\| | Cấu trúc | Số tiền chiếm ưu thế | Chữ số đầu nổi bật | Nhận xét |
|---|---:|---|---|---|---|
| 1st | 16 | Biclique 10 ví gửi → 6 ví nhận; mỗi ví nhận nhận từ đủ 10 ví gửi | **42** (79%), 171 (21%) | 4 (79%) | Chuyển tiền tự động, lặp lại một số tiền cố định |
| 2nd | 4 | Vòng hai chiều, ví 13 ↔ ví 294 khoảng 5 400 giao dịch mỗi chiều | 40, 40 000, 4 500, 4 000 | 4 (54%) | Tiền vào ≈ tiền ra ở mỗi ví (*zero-out*), luồng tiền vòng |
| 3rd | 21 | Phân tầng: 1 ví nguồn và 15 ví trung gian cùng gửi tới 4 ví trung tâm | **50** (47%), **2 000** (41%) | 5 (52%), 2 (42%) | Gần với dạng tripartite trong Hình 1b của bài báo |

Cả ba nhóm đều có cấu trúc mà dữ liệu ngẫu nhiên khó tạo ra: biclique, vòng tiền và phân tầng. Mỗi nhóm cũng lặp lại vài mức tiền cố định, giải thích độ lệch Benford rất lớn. Dữ liệu không có ngày giao dịch, nên không kiểm tra được tiêu chí thời gian như Bảng 3 của bài báo.

**Bảng 9. Kết quả theo phương pháp trên Ethereum**

| Phương pháp | #ví cảnh báo (gộp, thresholded) | #ví cảnh báo (không gộp, thresholded) | Thời gian, gộp (s) | Thời gian, không gộp (s) |
|---|---:|---:|---:|---:|
| AB | **41** | 4 | 460 | 399 |
| AB-thm2 | 0 | 4 | 460 | 399 |
| B-only | 4 984 | 4 984 | 38 | 24 |
| D-only | 1 134 | 11 | 388 | 3 093 |

AB-thm2 không báo gì trên đồ thị gộp. Lý do là bậc trung bình tính theo cặp ví của ba đồ thị con (7.9 / 2.5 / 8.3) đều nhỏ hơn ln n = 11.25: mỗi ví giao dịch với ít đối tác nhưng lặp lại rất nhiều lần, trái với giả định các cạnh độc lập của Định lý 2. Vì vậy, trên dữ liệu thật, danh sách 41 ví của AB là kết quả nên dùng để điều tra. Về thời gian, B-only nhanh nhất vì không cần bóc tỉa đồ thị. Cài đặt của nhóm viết bằng Python, còn bài báo dùng C++ cho bước tìm đồ thị con dày nhất, nên thời gian chạy không so sánh trực tiếp được với Hình 6 của bài báo.

---

## 5. Tổng kết

**Bảng 10. Tóm tắt ablation**

| Tiêu chí | AB | AB-thm2 | B-only | D-only |
|---|:-:|:-:|:-:|:-:|
| F1 = 1 trên dữ liệu tổng hợp (cụm ≥ 50 nút) | ✔ | ✔ | ✘ (0.917 ở Syn-50) | ✘ (0) |
| Phát hiện cụm 20 nút | ✘ | ✘ | ✘ | ✘ |
| Kiểm thử âm: tiệm phở | ✘ (12) | **✔ (0)** | ✘ (1) | ✔* (0) |
| Kiểm thử âm: chuỗi cửa hàng | ✘ (20) | ✘ (20) | ✘ (20) | ✘ (20) |
| Ethereum: danh sách gọn, đồ thị con thỏa Hệ quả 1 | **✔ (41 ví)** | ✘ (0 ví) | ✘ (4 984 ví) | ✘ (ψ < mật độ) |

1. AB tái lập đúng kết quả của bài báo trên dữ liệu tổng hợp. D-only cho đúng các giá trị F1 của HoloScope trong bài báo.
2. Benford là tín hiệu bắt buộc. Mật độ giúp bắt cụm lệch yếu và trả về cụm liên kết.
3. Điều kiện bậc của Định lý 2 (AB-thm2) là một **đánh đổi**, không phải bản cải tiến chắc chắn tốt hơn:
   - Trên dữ liệu tổng hợp: không đổi.
   - Trên tập phở: loại được báo nhầm do ngẫu nhiên (12 → 0).
   - Trên Ethereum: loại luôn cả 3 nhóm đáng ngờ nhất (41 → 0).
   
   Định lý chỉ cho điều kiện đủ, và nhóm đã nới hằng số từ > 750 xuống 1.
4. Giao dịch đồng giá hợp pháp là giới hạn chung của mọi biến thể. AntiBenford nên dùng để khoanh vùng điều tra, kết hợp với phân tích cấu trúc (Bảng 8).
