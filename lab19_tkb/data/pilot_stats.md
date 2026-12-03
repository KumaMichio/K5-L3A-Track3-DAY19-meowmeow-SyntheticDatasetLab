# Số liệu (verifier v2)

File log: data/pilot_runs.jsonl

## qwen2.5:1.5b  (prompt v1, chế độ JSON: tắt, nhiệt độ 0.7, bộ sinh đề v1)

- Số đề: 9, số lượt: 18, trung bình 8.4 giây/lượt
- PASS: 0/18 = 0.000
- Giữ lại sau khi bỏ trùng (cùng đề + cùng lịch): 0

| Mức | PASS / lượt | Pass rate | Đề có cả PASS lẫn FAIL | Kỳ vọng 1 − pᵏ − (1 − p)ᵏ | Đề luôn PASS | Đề luôn FAIL |
|---|---|---|---|---|---|---|
| de | 0/6 | 0.000 | 0/3 | 0.000 (k=2) | 0 | 3 |
| vua | 0/6 | 0.000 | 0/3 | 0.000 (k=2) | 0 | 3 |
| kho | 0/6 | 0.000 | 0/3 | 0.000 (k=2) | 0 | 3 |

| Mã lỗi | Số lượt có mã này | Số lượt có mã này là mã đầu tiên |
|---|---|---|
| SCHEMA | 9 | 9 |
| BAD_SLOT | 6 | 6 |
| DUPLICATE_CLASS | 2 | 0 |
| ROOM_CLASH | 5 | 2 |
| TEACHER_CLASH | 2 | 0 |
| CAPACITY | 7 | 1 |
| TEACHER_BUSY | 6 | 0 |

FAIL: 18 lượt. Một lượt FAIL có thể có nhiều mã, nên cột giữa cộng lại lớn hơn.

## qwen2.5:1.5b  (prompt v2, chế độ JSON: json, nhiệt độ 0.7, bộ sinh đề v1)

- Số đề: 9, số lượt: 18, trung bình 7.6 giây/lượt
- PASS: 1/18 = 0.056
- Giữ lại sau khi bỏ trùng (cùng đề + cùng lịch): 1

| Mức | PASS / lượt | Pass rate | Đề có cả PASS lẫn FAIL | Kỳ vọng 1 − pᵏ − (1 − p)ᵏ | Đề luôn PASS | Đề luôn FAIL |
|---|---|---|---|---|---|---|
| de | 1/6 | 0.167 | 1/3 | 0.278 (k=2) | 0 | 2 |
| vua | 0/6 | 0.000 | 0/3 | 0.000 (k=2) | 0 | 3 |
| kho | 0/6 | 0.000 | 0/3 | 0.000 (k=2) | 0 | 3 |

| Mã lỗi | Số lượt có mã này | Số lượt có mã này là mã đầu tiên |
|---|---|---|
| BAD_SLOT | 1 | 1 |
| DUPLICATE_CLASS | 5 | 4 |
| ROOM_CLASH | 11 | 6 |
| TEACHER_CLASH | 10 | 1 |
| CAPACITY | 12 | 4 |
| TEACHER_BUSY | 13 | 1 |

FAIL: 17 lượt. Một lượt FAIL có thể có nhiều mã, nên cột giữa cộng lại lớn hơn.

## qwen2.5:1.5b  (prompt v2, chế độ JSON: tắt, nhiệt độ 0.7, bộ sinh đề v1)

- Số đề: 9, số lượt: 18, trung bình 8.4 giây/lượt
- PASS: 1/18 = 0.056
- Giữ lại sau khi bỏ trùng (cùng đề + cùng lịch): 1

| Mức | PASS / lượt | Pass rate | Đề có cả PASS lẫn FAIL | Kỳ vọng 1 − pᵏ − (1 − p)ᵏ | Đề luôn PASS | Đề luôn FAIL |
|---|---|---|---|---|---|---|
| de | 1/6 | 0.167 | 1/3 | 0.278 (k=2) | 0 | 2 |
| vua | 0/6 | 0.000 | 0/3 | 0.000 (k=2) | 0 | 3 |
| kho | 0/6 | 0.000 | 0/3 | 0.000 (k=2) | 0 | 3 |

| Mã lỗi | Số lượt có mã này | Số lượt có mã này là mã đầu tiên |
|---|---|---|
| SCHEMA | 1 | 1 |
| MISSING_CLASS | 2 | 2 |
| DUPLICATE_CLASS | 4 | 2 |
| ROOM_CLASH | 9 | 7 |
| TEACHER_CLASH | 8 | 1 |
| CAPACITY | 11 | 3 |
| TEACHER_BUSY | 16 | 1 |

FAIL: 17 lượt. Một lượt FAIL có thể có nhiều mã, nên cột giữa cộng lại lớn hơn.

## qwen2.5:3b  (prompt v2, chế độ JSON: tắt, nhiệt độ 0.7, bộ sinh đề v1)

- Số đề: 9, số lượt: 18, trung bình 10.6 giây/lượt
- PASS: 1/18 = 0.056
- Giữ lại sau khi bỏ trùng (cùng đề + cùng lịch): 1

| Mức | PASS / lượt | Pass rate | Đề có cả PASS lẫn FAIL | Kỳ vọng 1 − pᵏ − (1 − p)ᵏ | Đề luôn PASS | Đề luôn FAIL |
|---|---|---|---|---|---|---|
| de | 1/6 | 0.167 | 1/3 | 0.278 (k=2) | 0 | 2 |
| vua | 0/6 | 0.000 | 0/3 | 0.000 (k=2) | 0 | 3 |
| kho | 0/6 | 0.000 | 0/3 | 0.000 (k=2) | 0 | 3 |

| Mã lỗi | Số lượt có mã này | Số lượt có mã này là mã đầu tiên |
|---|---|---|
| ROOM_CLASH | 2 | 2 |
| CAPACITY | 11 | 10 |
| TEACHER_BUSY | 15 | 5 |

FAIL: 17 lượt. Một lượt FAIL có thể có nhiều mã, nên cột giữa cộng lại lớn hơn.

## qwen2.5:3b  (prompt v2, chế độ JSON: tắt, nhiệt độ 0.7, bộ sinh đề v2)

- Số đề: 12, số lượt: 36, trung bình 8.7 giây/lượt
- PASS: 13/36 = 0.361
- Giữ lại sau khi bỏ trùng (cùng đề + cùng lịch): 11

| Mức | PASS / lượt | Pass rate | Đề có cả PASS lẫn FAIL | Kỳ vọng 1 − pᵏ − (1 − p)ᵏ | Đề luôn PASS | Đề luôn FAIL |
|---|---|---|---|---|---|---|
| de | 11/12 | 0.917 | 1/4 | 0.229 (k=3) | 3 | 0 |
| vua | 1/12 | 0.083 | 1/4 | 0.229 (k=3) | 0 | 3 |
| kho | 1/12 | 0.083 | 1/4 | 0.229 (k=3) | 0 | 3 |

| Mã lỗi | Số lượt có mã này | Số lượt có mã này là mã đầu tiên |
|---|---|---|
| BAD_SLOT | 1 | 1 |
| CAPACITY | 16 | 16 |
| TEACHER_BUSY | 20 | 6 |

FAIL: 23 lượt. Một lượt FAIL có thể có nhiều mã, nên cột giữa cộng lại lớn hơn.

**Tổng dataset giữ lại: 14 mẫu.**
