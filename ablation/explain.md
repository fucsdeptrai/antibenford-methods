# Giải thích 4 phương pháp trong ablation study

Tài liệu này giải thích bốn phương pháp được so sánh trong `run_ablations.py`: **AB**, **AB-thm2**, **B-only**, **D-only**. Cả bốn dùng chung dữ liệu: một đồ thị giao dịch, trong đó **nút** là tài khoản và **cạnh** là một giao dịch, mỗi cạnh mang **chữ số đầu** của số tiền (1–9).

Ý chung: nhóm gian lận thường (1) có số tiền lệch khỏi luật Benford và (2) giao dịch dày đặc với nhau. AB dùng cả hai tín hiệu; B-only và D-only mỗi cái bỏ đi một tín hiệu để xem tín hiệu đó quan trọng đến đâu.

---

## 0. Hai khái niệm nền

### Luật Benford

Với số tiền tự nhiên, chữ số đầu $d$ xuất hiện với xác suất

$$p_d = \log_{10}(1 + 1/d)$$

tức chữ số 1 chiếm ~30.1%, chữ số 2 ~17.6%, …, chữ số 9 chỉ ~4.6%.

### Điểm lệch Benford của một nút: $s(u)$

Với mỗi nút $u$, lấy chữ số đầu của **mọi giao dịch đi vào và đi ra** $u$, đếm số lần mỗi chữ số xuất hiện ($O_d$), rồi so với số lần kỳ vọng theo Benford ($E_d = n_u \cdot p_d$, $n_u$ là số giao dịch của $u$):

$$s(u) = \chi^2(u) = \sum_{d=1}^{9} \frac{(O_d - E_d)^2}{E_d}$$

- $s(u)$ nhỏ → giao dịch của $u$ trông tự nhiên.
- $s(u)$ lớn → giao dịch của $u$ lệch Benford, đáng ngờ.

Trong code: `node_scores()` gọi `node_chisquare(...)` của repo gốc.

---

## 1. AB — AntiBenford đầy đủ

**Ý tưởng:** tìm nhóm nút vừa **giao dịch dày đặc với nhau**, vừa mà **các giao dịch đó đều lệch Benford**.

### Bước 1 — Gán trọng số cho mỗi cạnh

$$W_{uv} = \sqrt{s(u)\, s(v)}$$

Đây là **trung bình nhân** điểm lệch của hai đầu cạnh. Tại sao dùng trung bình nhân?

- Cạnh chỉ có trọng số lớn khi **cả hai** đầu đều lệch. Nếu một đầu bình thường ($s \approx 0$) thì $W \approx 0$, dù đầu kia lệch rất mạnh.
- Nhờ vậy, một nút lệch đơn lẻ (ví dụ tiệm phở bán đồng giá) không kéo theo cả đám khách hàng bình thường vào nhóm đáng ngờ.

Ví dụ: $s(u) = 100$, $s(v) = 1$ → $W = 10$ (trung bình cộng sẽ là 50.5). $s(u) = s(v) = 100$ → $W = 100$.

Code: `run_ab()` — `math.sqrt(scores[u] * scores[v])`.

### Bước 2 — Greedy Peeling (bóc vỏ tham lam)

Mục tiêu: tìm tập nút $S$ có **mật độ trọng số** lớn nhất

$$f(S) = \frac{\text{tổng trọng số các cạnh bên trong } S}{|S|}$$

Tìm chính xác thì tốn kém, nên dùng thuật toán tham lam:

1. Bắt đầu với **toàn bộ đồ thị**.
2. Lặp: **xóa nút có tổng trọng số cạnh nhỏ nhất** (nút "đóng góp ít nhất"), cập nhật lại tổng trọng số của các nút hàng xóm.
3. Sau mỗi lần xóa, tính $f(S)$ của phần còn lại.
4. Khi đã xóa hết, trả về tập $S$ có $f(S)$ **lớn nhất** đã gặp.

Giống như bóc vỏ hành: lớp ngoài (nút bình thường, ít liên quan) bị bóc dần, còn lại lõi đặc nhất. Thuật toán này đảm bảo kết quả đạt ít nhất 1/2 mật độ tối ưu, chạy gần tuyến tính nhờ dùng heap (`fibheap.py`).

Code: `peel_top_k()` gọi `init_heap_dict_weighted` + `peel_by_edge` của repo gốc.

### Bước 3 — Top-3

Một đồ thị có thể có nhiều nhóm gian lận. Nên lặp 3 lần:

1. Chạy peeling → được nhóm thứ 1.
2. **Xóa các nút của nhóm 1** (cùng mọi cạnh dính tới chúng) khỏi đồ thị.
3. Chạy peeling trên phần còn lại → nhóm 2. Lặp lại → nhóm 3.

Ba nhóm trả về **không trùng nút** với nhau. Con số 3 khớp với dữ liệu tổng hợp (mỗi tập có đúng 3 cụm gian lận).

### Chế độ có ngưỡng của AB

Ở chế độ `thresholded`, một nhóm $S$ chỉ được báo khi thỏa **cả hai** điều kiện (`alert_ab()`):

- $\psi(S) > \rho(S)$, trong đó $\psi(S) = \chi^2(S)/|S|$ là độ lệch Benford của các cạnh trong $S$ chia theo số nút, và $\rho(S) = e(S)/|S|$ là mật độ (số cạnh chia số nút). Đây là ngưỡng từ **Hệ quả 1** của bài báo: với dữ liệu bình thường, $\psi(S)$ không vượt quá $\rho(S)$.
- p-value của kiểm định $\chi^2$ (8 bậc tự do) trên các cạnh của $S$ nhỏ hơn 0.05.

---

## 2. AB-thm2 — AB + điều kiện bậc trung bình

Giống hệt AB, chỉ thêm **một điều kiện nữa** khi báo động (`alert_ab_thm2()`):

$$\frac{2\,e(S)}{|S|} \ge \ln n$$

- Vế trái là **bậc trung bình** của nhóm: trung bình mỗi nút trong $S$ có bao nhiêu giao dịch nội bộ.
- $n$ là tổng số nút của đồ thị; với dữ liệu ở đây $\ln n \approx 6.3$–$6.7$.

**Tại sao cần?** Định lý 2 của bài báo (cơ sở cho ngưỡng Hệ quả 1) chỉ đúng khi nhóm đủ dày, cụ thể bậc trung bình cỡ $\Omega(\log n)$. Với nhóm quá thưa, ngưỡng $\psi > \rho$ không còn được đảm bảo và dễ báo nhầm.

Ví dụ thực tế ở tập tiệm phở: AB báo nhầm một **hình sao** gồm tiệm phở + 11 khách, mỗi người trả đúng 50.000đ. Nhóm này có 12 nút, 11 cạnh → bậc trung bình $2 \times 11 / 12 \approx 1.83 < 6.69$, nên AB-thm2 loại bỏ.

Lưu ý: hằng số trước $\ln n$ được chọn bằng 1, và điều kiện này được thêm **sau khi** đã xem kết quả tập phở, nên cần kiểm chứng lại trên dữ liệu mới. Ở chế độ raw, AB-thm2 giống hệt AB.

---

## 3. B-only — chỉ dùng tín hiệu Benford

**Bỏ đi:** cấu trúc đồ thị (ai giao dịch với ai).

**Cách làm** (`run_b_only()`):

1. Tính $s(u)$ cho mọi nút (giống AB).
2. Sắp xếp các nút theo $s(u)$ giảm dần.
3. **Chế độ raw: lấy đúng bằng số nút AB đã lấy.** Ví dụ trên Syn-80, AB tìm được 3 nhóm, mỗi nhóm 80 nút. Khi đó B-only lấy 80 nút đứng đầu danh sách làm nhóm 1, 80 nút tiếp theo làm nhóm 2, 80 nút tiếp theo làm nhóm 3.
   - *Vì sao:* để hai phương pháp báo **cùng số lượng** nút, khi đó chỉ còn so ai chọn đúng hơn. Nếu số lượng khác nhau, F1 bị lẫn giữa "chọn ai" và "chọn bao nhiêu" (xem mục 6.4).
   - *Hơi ưu ái B-only:* tự B-only không biết nên lấy bao nhiêu. Con số 80 là AB "mách" cho nó. Ngoài thực tế B-only không có thông tin này, nên đây là kết quả **tốt nhất** B-only có thể đạt (cận trên).
   - "Nhóm" của B-only chỉ là một đoạn cắt trong danh sách, không phải cụm nút quen nhau.
4. **Chế độ có ngưỡng: chỉ báo nút lệch đủ mạnh** (`b_only_threshold_nodes()`). Không ai mách số lượng. B-only tự báo mọi nút có p-value của $s(u)$ nhỏ hơn $0.05 / n$. Kết quả có thể là 0 nút hoặc hàng nghìn nút.
   - *p-value:* xác suất một nút **bình thường** lệch Benford mạnh như vậy chỉ do may rủi. Càng nhỏ càng đáng ngờ.
   - *Vì sao chia cho n (hiệu chỉnh Bonferroni):* kiểm định 720 nút, mỗi nút ở ngưỡng 0.05, thì dù dữ liệu sạch vẫn có khoảng 5% × 720 ≈ 36 nút bị báo oan. Điều này giống như cho 720 người tung đồng xu: thế nào cũng có người ra 5 lần ngửa liên tiếp. Chia ngưỡng cho n giữ xác suất có dù chỉ 1 nút bị báo oan trên cả đồ thị ≤ 5%.
   - *Quy ra điểm:* với 720 nút, cần $s(u) > 32.7$, thay vì $> 15.5$ nếu không hiệu chỉnh.
   - *Cái giá:* ngưỡng chặt nên nút lệch yếu bị bỏ sót (ví dụ cụm chữ số 1 ở Syn-50 chỉ bắt được 54%).

**Điểm yếu:**

- Xét từng nút riêng lẻ, nên nút lệch yếu (ví dụ cụm toàn chữ số 1 — vốn đã chiếm 30% theo Benford) dễ bị bỏ sót.
- "Nhóm" trả về chỉ là một đoạn trong danh sách xếp hạng, **không phải một cụm liên kết**: nút của các cụm khác nhau bị trộn lẫn.
- Dễ báo nhầm một nút lệch đơn lẻ không có thông đồng (tiệm phở).

---

## 4. D-only — chỉ dùng mật độ

**Bỏ đi:** tín hiệu Benford.

**Cách làm** (`run_d_only()`): chạy đúng Greedy Peeling + top-3 như AB, nhưng **mọi cạnh có trọng số bằng 1**. Khi đó $f(S)$ chỉ là số cạnh chia số nút, tức đi tìm nhóm giao dịch dày đặc nhất, bất kể số tiền.

**Chế độ có ngưỡng** (`alert_d_only()`): báo nhóm khi mật độ của nó **gấp ít nhất 2 lần** mật độ toàn đồ thị:

$$\frac{e(S)/|S|}{e(V)/|V|} \ge 2$$

**Điểm yếu:** trong dữ liệu tổng hợp, cụm gian lận thực ra **thưa hơn** trung bình đồ thị. Vì vậy D-only thường trả về gần như toàn bộ đồ thị, và ở chế độ có ngưỡng không bao giờ báo gì.

---

## 5. Tóm tắt so sánh

| Phương pháp | Tín hiệu Benford | Cấu trúc đồ thị | Trọng số cạnh | Điều kiện báo (chế độ ngưỡng) |
|---|:---:|:---:|---|---|
| AB | Có | Có | $\sqrt{s(u)s(v)}$ | $\psi(S) > \rho(S)$ và p < 0.05 |
| AB-thm2 | Có | Có | $\sqrt{s(u)s(v)}$ | như AB, thêm bậc TB $\ge \ln n$ |
| B-only | Có | Không | — (xếp hạng nút) | p-value nút < 0.05 / n |
| D-only | Không | Có | 1 | mật độ ≥ 2 × mật độ toàn đồ thị |

Hai chế độ chạy cho mọi phương pháp:

- **raw**: luôn báo đủ top-3 nhóm tìm được.
- **thresholded**: chỉ báo nhóm/nút vượt qua kiểm định ở cột cuối.

Kết quả chạy chi tiết xem `result.md`.

---

## 5b. Ý nghĩa của từng điều kiện báo

Mỗi điều kiện ở cột cuối bảng trên trả lời một câu hỏi khác nhau. Mục này giải thích điều kiện đó đo cái gì, vì sao chọn ngưỡng đó, và khi nào nó sai.

### Điều kiện ①: $\psi(S) > e(S)/|S|$ (Hệ quả 1). Dùng bởi AB, AB-thm2

**Đo cái gì.** Nhân hai vế với $|S|$, điều kiện tương đương với

$$\chi^2(S) > e(S),$$

tức là **mỗi giao dịch trong nhóm đóng góp trung bình hơn 1 đơn vị χ²**. Đây là cách đọc dễ nhất:

- Nếu các giao dịch tuân theo Benford, χ² của cả nhóm chỉ dao động quanh **8** (bằng số bậc tự do), dù nhóm có 100 hay 100 000 giao dịch. Chia cho số giao dịch, mức đóng góp mỗi giao dịch tiến về 0.
- Nếu các giao dịch có số tiền "cài sẵn", χ² tăng **tỉ lệ thuận** với số giao dịch, nên mức đóng góp mỗi giao dịch giữ ở mức lớn hơn 1.

**Vì sao ngưỡng là $e(S)/|S|$ mà không phải hằng số.** Thuật toán không kiểm định một nhóm cho trước. Nó **chủ động lục tìm nhóm lệch nhất** trong vô số nhóm có thể có. Vì vậy, kể cả với dữ liệu sạch, nhóm tìm được cũng sẽ lệch hơn mức trung bình một cách "may mắn". Định lý 2 chứng minh rằng mức lệch may mắn này **không vượt quá khoảng $\varepsilon^2 \cdot e(S)/|S|$**, với $\varepsilon < 1$. Do đó $e(S)/|S|$ đóng vai trò **trần của nhiễu**: vượt trần nghĩa là độ lệch không giải thích được bằng ngẫu nhiên.

**Ví dụ:**

| Nhóm | χ²(S) | e(S) | Kết quả |
|---|---:|---:|:-:|
| Ethereum, nhóm 1 của AB | 103 867 | 18 476 | ✔ (≈ 5.6 mỗi giao dịch) |
| Ethereum, nhóm 1 của D-only | 2 605 | 22 434 | ✘ (≈ 0.12 mỗi giao dịch) |
| Chuỗi 20 cửa hàng đồng giá | 4 419 | 380 | ✔ (≈ 11.6 mỗi giao dịch) |

**Khi nào sai:**

- Không phân biệt được lệch hợp pháp (giá cố định) với lệch gian lận. Ví dụ là chuỗi cửa hàng ở trên.
- Trần nhiễu chỉ được đảm bảo khi nhóm **đủ dày** (xem điều kiện ③). Với nhóm thưa, điều kiện ① dễ thỏa do ngẫu nhiên.

### Điều kiện ②: p-value của kiểm định χ² (8 bậc tự do) < 0.05. Dùng bởi AB, AB-thm2

**Đo cái gì.** Xác suất để các giao dịch của nhóm lệch Benford ít nhất mức này, **nếu thực sự chúng tuân theo Benford**. p < 0.05 nghĩa là χ²(S) > 15.5.

**Vì sao cần thêm điều kiện này.** Điều kiện ① so độ lệch với mật độ. Khi nhóm có ít giao dịch, vế phải $e(S)$ rất nhỏ, nên ① có thể thỏa chỉ với một độ lệch không có ý nghĩa thống kê. Điều kiện ② đòi hỏi bản thân độ lệch phải **đủ lớn so với mức dao động bình thường**. Ví dụ: Syn-20 có χ² = 7.7, p = 0.46, nên không đủ bằng chứng.

**Khi nào sai:**

- **Thiên lệch chọn lọc.** Nhóm được chọn chính vì nó lệch nhất, nên p-value tính như thể nhóm được chọn ngẫu nhiên là quá lạc quan. Đó là lý do ② chỉ là điều kiện phụ, còn ① là điều kiện chính.
- **Dữ liệu rất lớn.** Với hàng nghìn giao dịch, mọi lệch nhỏ đều cho p ≈ 0. Trên Ethereum, cả toàn mạng cũng có p ≈ 0, nên ở đó ② không lọc được gì và ① làm toàn bộ việc lọc.
- **Nhóm quá ít giao dịch.** Xấp xỉ χ² cần mỗi ô có kỳ vọng ≥ 5, tức nhóm cần khoảng ≥ 110 giao dịch (vì $p_9 \approx 0.046$). Dưới mức đó p-value kém chính xác.

### Điều kiện ③: bậc trung bình $2e(S)/|S| \ge \ln n$ (theo Định lý 2). Chỉ AB-thm2

**Đo cái gì.** Trung bình mỗi nút trong nhóm có **ít nhất ln n giao dịch nội bộ**. ln n tăng rất chậm theo kích thước đồ thị:

| n | 540 | 720 | 801 | 76 873 |
|---|---:|---:|---:|---:|
| ln n | 6.29 | 6.58 | 6.69 | 11.25 |

**Vì sao cần.** Đây là **điều kiện để điều kiện ① đáng tin**. Định lý 2 chỉ đảm bảo trần nhiễu ở ① cho nhóm đủ dày. Trực giác:

- Đồ thị càng lớn thì số nhóm ứng viên càng nhiều. Riêng số nhóm k nút đã cỡ $n^k$.
- Muốn **tất cả** các nhóm đó đồng thời không lệch do may mắn, mỗi nút cần đóng góp đủ nhiều giao dịch làm "bằng chứng". Lượng bằng chứng cần thiết tăng theo log của số ứng viên, tức theo $\log n$.
- Nhóm thưa thì mỗi nút chỉ có 1–2 giao dịch. Khi đó rất dễ tìm được một nhóm mà các giao dịch tình cờ cùng chữ số đầu.

**Ví dụ:** ở tập phở, AB báo một hình sao gồm tiệm phở và 11 khách. Bậc trung bình của nhóm là 1.83 < 6.69, nên AB-thm2 loại nhóm này. Đúng, vì nhóm này lệch là do chọn lọc chứ không phải thông đồng.

**Khi nào sai:**

- **Loại cả bất thường thật mà thưa.** Trên Ethereum, ba nhóm của AB có bậc tính theo cặp ví là 7.9, 2.5, 8.3, đều < 11.25, nên bị loại hết. Các ví này giao dịch với ít đối tác nhưng lặp lại hàng nghìn lần.
- **Hằng số được nới rất nhiều.** Định lý thật đòi bậc ≥ $C_\varepsilon \ln n$ với $C_\varepsilon > 750$. Nhóm dùng $C = 1$. Định lý chỉ cho **điều kiện đủ**: nhóm dưới ngưỡng không có nghĩa là nhiễu, chỉ là lý thuyết không bảo đảm được cho nó.

### Điều kiện ④: p-value của $s(u)$ < 0.05 / n (Bonferroni). Chỉ B-only

**Đo cái gì.** Kiểm định **từng nút riêng lẻ**: các giao dịch của nút $u$ có lệch Benford có ý nghĩa thống kê không. Với dữ liệu sạch, $s(u)$ tuân theo phân phối χ² với 8 bậc tự do.

**Vì sao chia cho n.** Khi kiểm định n nút, mỗi nút ở mức 0.05, thì dù dữ liệu sạch vẫn có trung bình **0.05·n nút bị báo nhầm**. Ví dụ với 720 nút là khoảng 36 nút. Chia ngưỡng cho n (hiệu chỉnh Bonferroni) giữ xác suất có **ít nhất một** báo nhầm trên toàn đồ thị ≤ 5%. Trên thực tế, nút cần có $s(u)$ lớn hơn khoảng:

| n | 540 | 720 | 801 | 76 873 |
|---|---:|---:|---:|---:|
| Ngưỡng $s(u)$ | 32.0 | 32.7 | 33.0 | 43.7 |

(so với 15.5 nếu không hiệu chỉnh)

**Khi nào sai:**

- **Quá chặt với nút lệch yếu.** Ví dụ cụm chữ số 1, vì chữ số 1 vốn đã chiếm 30%. Nút ít giao dịch cũng gần như không bao giờ đạt ngưỡng.
- **Không nhìn cấu trúc đồ thị.** Một nút lệch đơn lẻ (tiệm phở) vẫn bị báo, và kết quả là một danh sách nút rời rạc, không phải nhóm. Trên Ethereum danh sách dài 4 984 ví.

### Điều kiện ⑤: mật độ nhóm ≥ 2 × mật độ toàn đồ thị. Chỉ D-only

**Đo cái gì.** Nhóm có **dày gấp đôi mức trung bình** không, tức mỗi nút có gấp đôi số giao dịch nội bộ so với một nút bình thường. Điều kiện này **không xét số tiền**.

**Vì sao là 2.** Đây là ngưỡng kinh nghiệm (`DENSITY_FACTOR = 2.0`), **không có cơ sở lý thuyết hay kiểm định thống kê**. Nó chỉ thể hiện ý "dày rõ rệt hơn bình thường". Điều kiện này được dùng để D-only có một chế độ có ngưỡng tương ứng với các phương pháp khác.

**Khi nào sai:**

- **Dày không có nghĩa là gian lận.** Trên Ethereum, D-only báo 1 134 ví: là các sàn hoặc ví giao dịch nhiều, nhưng phân phối số tiền gần Benford.
- **Trên dữ liệu tổng hợp không bao giờ đạt.** Cụm gian lận không dày hơn cụm thường. Vì vậy nhóm dày nhất mà D-only tìm được gần như là cả đồ thị (tỉ lệ ≈ 1 < 2).

### Tóm tắt: mỗi điều kiện trả lời câu hỏi gì

| Điều kiện | Câu hỏi | Cơ sở | Thiếu nó thì sao |
|---|---|---|---|
| ① χ²(S) > e(S) | Độ lệch có vượt trần nhiễu của việc "lục tìm nhóm lệch nhất" không? | Hệ quả 1 (bài báo) | Nhóm nào thuật toán tìm ra cũng bị báo |
| ② p < 0.05 | Độ lệch có ý nghĩa thống kê không? | Kiểm định χ² chuẩn | Nhóm ít giao dịch dễ lọt qua ① |
| ③ bậc ≥ ln n | Nhóm có đủ dày để ① đáng tin không? | Định lý 2 (bài báo), hằng số nới từ > 750 xuống 1 | Báo nhầm nhóm thưa lệch do ngẫu nhiên (tiệm phở) |
| ④ p(s(u)) < 0.05/n | Riêng nút này có lệch không, sau khi tính đến việc kiểm n nút? | Kiểm định χ² + Bonferroni | ≈ 5% số nút bị báo nhầm |
| ⑤ mật độ ≥ 2× | Nhóm có dày rõ rệt không? | Kinh nghiệm, không có lý thuyết | — |

---

## 6. Cách đọc các cột trong bảng kết quả

Bảng F1 trong `result.md` (Bảng 2) có các cột sau:

| AB raw | AB-thm2 raw | B-only raw | D-only raw | AB thr | AB-thm2 thr | B-only thr | D-only thr | Bài báo: AB | Bài báo: HoloScope |
|---|---|---|---|---|---|---|---|---|---|

Tên mỗi cột ghép từ **phương pháp** (mục 1–4) và **chế độ chạy** (raw hoặc thr = thresholded). 4 phương pháp × 2 chế độ cho ra 8 cột đầu. Hai cột cuối là số liệu của bài báo, đặt cạnh để đối chiếu. Mỗi ô là **F1 tính theo nút**: so tập nút bị báo với tập nút gian lận thật.

### 6.1. Hai chế độ: raw và thr

| Chế độ | Báo cái gì | Câu hỏi trả lời | Nguồn trong bài báo |
|---|---|---|---|
| **raw** | Luôn trả đủ top-3 nhóm, kể cả khi dữ liệu sạch | "Nếu bắt buộc phải chỉ ra 3 nhóm, phương pháp có xếp đúng nhóm gian lận lên đầu không?" (đo khả năng **xếp hạng**) | Mục 4.2 (`trans.md:193`): "tìm 3 đầu ra hàng đầu của Thuật toán 1… lặp lại ba lần" |
| **thr** | Chỉ báo nhóm/nút vượt qua kiểm định ở mục 5; có thể không báo gì | "Phương pháp có tự quyết định được là có gian lận hay không?" (đo khả năng **ra quyết định**) | Dòng 7–8 của Thuật toán 1 (`trans.md:153`): `if not ψ(S) ≫ ψ(V) then return ∅` |

Hai lưu ý về chế độ:

- Kết quả trong bài báo tương ứng với chế độ **raw**, vì bài báo lấy top-3 trên dữ liệu tổng hợp.
- Bài báo không định lượng ký hiệu "≫". Chế độ thr của nhóm dùng tiêu chí ψ(S) > e(S)/|S| (Định nghĩa 1 và Hệ quả 1, `trans.md:102,132`) cộng thêm p-value < 0.05. Ngưỡng p-value là do nhóm tự đặt.

### 6.2. Ý nghĩa từng cột

| Cột | Ý nghĩa |
|---|---|
| **AB raw** | AntiBenford đầy đủ, báo top-3 nhóm. Đây là cách bài báo chạy. |
| **AB-thm2 raw** | Luôn **giống hệt AB raw**, vì điều kiện bậc chỉ áp dụng lúc quyết định có báo hay không. Giữ cột này để bảng đủ cặp. |
| **B-only raw** | Xếp nút theo s(u), cắt 3 nhóm **cùng kích thước với 3 nhóm của AB**. Vì được biết trước kích thước, đây là cận trên, hơi ưu ái B-only. |
| **D-only raw** | Greedy Peeling với mọi cạnh có trọng số 1, lấy top-3 nhóm dày nhất. Trên dữ liệu tổng hợp nó gần như trả về toàn đồ thị. |
| **AB thr** | AB, chỉ báo nhóm có ψ(S) > e(S)/\|S\| và p < 0.05. |
| **AB-thm2 thr** | Như AB thr, thêm điều kiện bậc trung bình 2e(S)/\|S\| ≥ ln n. Đây là **cột duy nhất mà AB-thm2 khác AB.** |
| **B-only thr** | Báo mọi nút có p-value của s(u) < 0.05/n (hiệu chỉnh Bonferroni). Kết quả là danh sách nút, không phải nhóm. |
| **D-only thr** | Báo nhóm có mật độ ≥ 2 lần mật độ toàn đồ thị. Trên dữ liệu tổng hợp không nhóm nào đạt, vì cụm gian lận thưa hơn trung bình, nên F1 = 0. |
| **Bài báo: AB** | F1 của AntiBenford trong Hình 2 của bài báo (`trans.md:193`). So với cột **AB raw**. |
| **Bài báo: HoloScope** | F1 của HoloScope, một phương pháp đối thủ trong bài báo. Bài báo ghi nhận HoloScope "xuất ra toàn bộ đồ thị", nên so được với cột **D-only raw**. |

Số liệu ở hai cột "Bài báo" được **đọc bằng mắt từ Hình 2** (bài báo không có bảng số), nên ghi kèm dấu ≈.

### 6.3. So sánh cặp cột nào để rút ra điều gì

| So sánh | Trả lời câu hỏi |
|---|---|
| AB raw ↔ Bài báo: AB | Nhóm có tái lập được kết quả của bài báo không? |
| AB ↔ B-only (cùng chế độ) | Bỏ cấu trúc đồ thị thì mất gì? → Bỏ sót cụm lệch yếu (cụm chữ số 1). |
| AB ↔ D-only (cùng chế độ) | Bỏ Benford thì mất gì? → Mất gần hết khả năng phát hiện. |
| D-only raw ↔ Bài báo: HoloScope | Một phương pháp chỉ dựa vào mật độ có hành xử giống đối thủ trong bài báo không? → Giống: cả hai trả về toàn đồ thị. |
| AB thr ↔ AB-thm2 thr | Điều kiện của Định lý 2 có giúp gì không? → Trên dữ liệu tổng hợp không đổi; khác biệt chỉ thấy ở kiểm thử âm và Ethereum. |
| X raw ↔ X thr | Phương pháp X có tự ra quyết định đúng được không, hay chỉ xếp hạng tốt? |

### 6.4. Vì sao khi so khả năng xếp hạng phải cho cùng số lượng nút

Hai phương pháp báo số lượng nút khác nhau thì **vẫn tính và so F1 được**. Vấn đề là F1 khi đó **lẫn hai yếu tố**, nên không biết phương pháp nào thực sự nhận diện kẻ gian giỏi hơn.

**Hai việc khác nhau mà một phương pháp phải làm:**

1. **Chọn ai:** xếp kẻ gian lên đầu danh sách (khả năng xếp hạng).
2. **Chọn bao nhiêu:** quyết định cắt danh sách ở đâu (khả năng đặt ngưỡng).

Khi số lượng báo khác nhau, F1 phản ánh cả hai việc cùng lúc. Một phương pháp có thể bị điểm thấp chỉ vì **cắt sai chỗ**, dù **xếp hạng rất tốt**.

**Ví dụ trên Syn-80** (720 nút, trong đó 240 là gian lận):

| Phương pháp | Số nút báo | Số đúng | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| X | 240 | 200 | 0.83 | 0.83 | **0.83** |
| Y | 720 (cả đồ thị) | 240 | 0.33 | 1.00 | **0.50** |
| Z | 10 | 10 | 1.00 | 0.04 | **0.08** |

Nhìn F1 thì X giỏi nhất. Nhưng có thể Y và Z **xếp hạng còn tốt hơn X**: 240 nút đứng đầu danh sách của Y có khi đều là kẻ gian. Y chỉ thua vì báo quá nhiều, Z thua vì báo quá ít. Đây chính là trường hợp của **D-only raw**: nó trả về gần cả đồ thị nên F1 = 0.5 trên Syn-80, và con số đó không cho biết D-only xếp hạng tốt hay tồi.

Thay đổi số lượng báo cũng làm thay đổi điểm một cách "rẻ tiền":

- **Báo tất cả:** recall = 1, chắc chắn không bỏ sót ai.
- **Chỉ báo 1 nút chắc chắn nhất:** precision = 1.

F1 phạt cả hai cách này, nhưng không tách được phần điểm nào do xếp hạng, phần nào do số lượng.

**Khi cho cùng số lượng:** nếu bắt mọi phương pháp báo đúng 240 nút, yếu tố "chọn bao nhiêu" bị loại bỏ. Khi đó precision = recall = F1, và F1 chỉ còn đo **ai chọn đúng người hơn**. Đó là lý do ở chế độ raw, B-only được cắt danh sách theo đúng kích thước 3 nhóm của AB.

**Hai chế độ đo hai thứ khác nhau:**

| Chế độ | Số lượng báo | Đo cái gì |
|---|---|---|
| **raw** (B-only cùng kích thước với AB) | Giống nhau | Chỉ khả năng **xếp hạng**: ai được chọn |
| **thresholded** | Mỗi phương pháp tự quyết | Cả hai: **ai** và **bao nhiêu**, giống khi dùng thật |

Vì vậy, so các phương pháp có số lượng báo khác nhau ở chế độ thresholded là **hợp lệ**: chế độ này được thiết kế để đánh giá cả khả năng tự quyết định số lượng. Chỉ khi muốn tách riêng câu hỏi "phương pháp nào nhận diện kẻ gian tốt hơn" thì mới cần cố định số lượng như ở chế độ raw.

**Lưu ý:** ở chế độ raw chỉ có B-only được ép theo kích thước của AB. D-only raw vẫn tự trả về nhóm có kích thước riêng (thường là gần cả đồ thị), nên F1 của D-only raw vẫn lẫn hai yếu tố như ví dụ Y ở trên.

### 6.5. Định lý 2 trong bài báo và trong AB-thm2

- **Trong bài báo** (`trans.md:113`): với dữ liệu sạch, mọi đồ thị con có bậc trung bình ≥ C_ε·log n, với C_ε = 36/(0.048·ε²) > 750, đều có phân phối chữ số đầu sát Benford. Định lý này là **cơ sở lý thuyết** cho tiêu chí ψ(S) > e(S)/|S|. Bài báo **không dùng nó làm bộ lọc** trong thuật toán.
- **Trong AB-thm2**: nhóm lấy điều kiện bậc của định lý làm bộ lọc, nhưng chọn hằng số C = 1 (bậc ≥ ln n), lỏng hơn khoảng 750 lần so với định lý. Nếu dùng đúng hằng số của định lý, gần như mọi cụm thật đều bị loại. Ví dụ ở Syn-80: định lý đòi bậc ≥ 750 × ln 720 ≈ 4 900, trong khi cụm thật chỉ có bậc ≈ 48.
- **Hệ quả:** AB-thm2 là một **đánh đổi giữa precision và recall**, không phải bản cải tiến chắc chắn tốt hơn.
  - Trên tập phở: giảm báo nhầm từ 12 xuống 0.
  - Trên Ethereum: loại cả 3 nhóm đáng ngờ nhất, từ 41 ví xuống 0.
