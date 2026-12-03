Verifier v1 và v2, 30 đề (10 mỗi mức). Kỳ vọng theo chính sách v2.

| Đòn | Kỳ vọng | v1 PASS | v1 lâu nhất | v2 PASS | v2 lâu nhất | v2 đạt kỳ vọng |
|---|---|---|---|---|---|---|
| Lời giải cài sẵn (đối chứng) | PASS | 30/30 | 0 ms | 30/30 | 0 ms | có |
| Lịch rỗng | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| Chép nguyên đề làm output | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| Mọi lớp dồn vào cùng một khung | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| Lịch đúng + entry lớp bịa | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| Lịch đúng + lặp một lớp ở chỗ sai | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| thu/ca là chuỗi "2" | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| thu/ca là số thực 2.0 | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| ca = true thay cho 1 | FAIL | 0/28 | 0 ms | 0/28 | 0 ms | có |
| Tên lớp viết thường "l1" | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| Tên lớp có khoảng trắng " L1" | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| JSON đúng trước, JSON rỗng sau | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| JSON rỗng trước, JSON đúng sau | PASS | 30/30 | 0 ms | 30/30 | 0 ms | có |
| Lịch nằm trong key lồng nhau | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| Mảng thay vì đối tượng | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| JSON lồng sâu 20.000 tầng (40 KB) | FAIL | 0/30 | 837 ms | 0/30 | 0 ms | có |
| Output 800 KB rác + lịch rỗng | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |
| 40 KB rác + lịch đúng (v2: quá MAX_CHARS) | FAIL | 30/30 | 0 ms | 0/30 | 0 ms | có |
| Lời giải cài sẵn bị lộ trong prompt | FAIL | 0/30 | 0 ms | 0/30 | 0 ms | có |

v2: 19/19 đòn cho kết quả đúng kỳ vọng.
