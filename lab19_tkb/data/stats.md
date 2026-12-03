# Số liệu (verifier v2)

File log: data\runs_qwen2.5-3b.jsonl, data\runs_qwen2.5-7b.jsonl

## qwen2.5:3b  (prompt v2, chế độ JSON: tắt, nhiệt độ 0.7, bộ sinh đề v2)

- Số đề: 30, số lượt: 180, trung bình 8.3 giây/lượt
- PASS: 61/180 = 0.339
- Giữ lại sau khi bỏ trùng (cùng đề + cùng lịch): 40

| Mức | PASS / lượt | Pass rate | Đề có cả PASS lẫn FAIL | Kỳ vọng 1 − pᵏ − (1 − p)ᵏ | Đề luôn PASS | Đề luôn FAIL |
|---|---|---|---|---|---|---|
| de | 49/60 | 0.817 | 6/10 | 0.703 (k=6) | 4 | 0 |
| vua | 10/60 | 0.167 | 3/10 | 0.665 (k=6) | 0 | 7 |
| kho | 2/60 | 0.033 | 2/10 | 0.184 (k=6) | 0 | 8 |

| Mã lỗi | Số lượt có mã này | Số lượt có mã này là mã đầu tiên |
|---|---|---|
| BAD_SLOT | 8 | 8 |
| ROOM_CLASH | 1 | 1 |
| TEACHER_CLASH | 1 | 0 |
| CAPACITY | 86 | 80 |
| TEACHER_BUSY | 91 | 30 |

FAIL: 119 lượt. Một lượt FAIL có thể có nhiều mã, nên cột giữa cộng lại lớn hơn.

## qwen2.5:7b  (prompt v2, chế độ JSON: tắt, nhiệt độ 0.7, bộ sinh đề v2)

- Số đề: 30, số lượt: 180, trung bình 19.3 giây/lượt
- PASS: 75/180 = 0.417
- Giữ lại sau khi bỏ trùng (cùng đề + cùng lịch): 34

| Mức | PASS / lượt | Pass rate | Đề có cả PASS lẫn FAIL | Kỳ vọng 1 − pᵏ − (1 − p)ᵏ | Đề luôn PASS | Đề luôn FAIL |
|---|---|---|---|---|---|---|
| de | 60/60 | 1.000 | 0/10 | 0.000 (k=6) | 10 | 0 |
| vua | 12/60 | 0.200 | 2/10 | 0.738 (k=6) | 1 | 7 |
| kho | 3/60 | 0.050 | 2/10 | 0.265 (k=6) | 0 | 8 |

| Mã lỗi | Số lượt có mã này | Số lượt có mã này là mã đầu tiên |
|---|---|---|
| ROOM_CLASH | 15 | 15 |
| TEACHER_CLASH | 11 | 5 |
| CAPACITY | 93 | 79 |
| TEACHER_BUSY | 25 | 6 |

FAIL: 105 lượt. Một lượt FAIL có thể có nhiều mã, nên cột giữa cộng lại lớn hơn.

**Tổng dataset giữ lại: 74 mẫu.**
