# Chạy mã tham chiếu 1057e46 trên ETH-Jan-2018

Dùng CSV gốc `eth_token_jan2018.csv`. Tiền xử lý tái hiện quy tắc lọc, histogram, Pearson χ² và cách gán trọng số cạnh của notebook bằng mảng NumPy. Số giao dịch, số nút, số cạnh vô hướng và χ² toàn mạng khớp với đầu ra đã lưu trong notebook.

- Toàn mạng gồm 4,279,799 giao dịch, 1,761,571 nút và 2,703,193 cạnh vô hướng.
- χ² toàn mạng là 160315.893 và Ψ là 0.09101.
- Tổng trọng số là 177,596,477,898. Solver chạy tạm thời với số nguyên 64 bit và bộ nhớ được cấp phát bằng vector để xử lý đầu vào có tổng trọng số vượt giới hạn 32 bit.

| Cụm | Số nút | Giao dịch nội bộ | Ψ lượt chạy | Ψ Bảng 2 của paper |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 7 | 5 | 4.64 | 14.40 |
| 2 | 5 | 17,671 | 8501.12 | 7.59 |
| 3 | 3 | 3 | 2.39 | 11.14 |
| 4 | 95 | 1,179 | 6.60 | 35.75 |
| 5 | 19 | 5,833 | 91.13 | 5.96 |

Cột Bảng 2 ghi theo thứ tự báo cáo của paper. Thứ hạng trong hai cột có thể ứng với các tập nút khác nhau.

[Thống kê JSON](summary.json) · [Log solver](ipnw64.log) · [Patch chạy tạm 64 bit](solver_64bit.diff)
