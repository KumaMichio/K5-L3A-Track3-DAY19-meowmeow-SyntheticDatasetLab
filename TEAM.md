# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): meowmeow
- Lớp: L3A
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): thư mục [`lab19_tkb/`](lab19_tkb/) trong repo https://github.com/KumaMichio/K5-L3A-Track3-DAY19-meowmeow-SyntheticDatasetLab (README: [`lab19_tkb/README.md`](lab19_tkb/README.md))
- Task nhóm chọn: Xếp thời khoá biểu. Model nhận đề tiếng Việt (lớp, giáo viên, phòng có sức chứa, giờ giáo viên bận) và trả lịch dạng JSON. Verifier bằng code kiểm 5 luật (mỗi lớp đúng 1 lần, không trùng phòng, không trùng giáo viên, đủ sức chứa, tránh giờ bận). Giữ các lịch PASS làm dataset.

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.

  | Khái niệm | Nằm ở đâu trong `lab19_tkb/` |
  |---|---|
  | `reset` (giao đề mới) | `gen.py` sinh đề theo seed và mức khó, `prompt.py` dựng prompt tiếng Việt |
  | action | Lịch JSON model trả về: `{"lich": [{"lop", "thu", "ca", "phong"}, ...]}` |
  | `step` (chấm action) | `verify.py`: `verify(đề, output)` trả PASS/FAIL kèm danh sách mã lỗi |
  | Vòng chạy | `run.py` gọi model qua Ollama nhiều lượt mỗi đề, `stats.py` chấm lại toàn bộ log |
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Phan Sỹ Hùng | 2A202603420 | Environment, Verifier, Dataset và README |
|   2 | Dương Minh Tân | 2A202603464 | Dataset và README (chạy qwen2.5:7b) |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## PhanSyHung-2A202603420

### Phần việc phụ trách

Cả phần 1 (environment, verifier) và phần 2 (sinh, chấm, lọc), cùng README. Toàn bộ thư mục
`lab19_tkb/`, trừ lượt chạy qwen2.5:7b (Tân làm theo `lab19_tkb/HANDOFF_TAN.md`, xem mục của Tân).

### Đóng góp cụ thể

- **Environment:** `gen.py` sinh đề xếp thời khoá biểu theo seed, 3 mức khó, có lời giải cài sẵn nên
  đề nào cũng giải được. `prompt.py` dựng prompt tiếng Việt, không đưa lời giải vào.
- **Verifier:** `verify.py` kiểm 5 luật (mỗi lớp đúng 1 lần, không trùng phòng, không trùng giáo viên,
  đủ sức chứa, tránh giờ bận), cùng các kiểm tra parse và định dạng. Trả PASS/FAIL kèm 11 mã lỗi.
  `test_verify.py` kiểm: lời giải cài sẵn PASS, lời giải khác tìm bằng vét cạn cũng PASS, từng mã lỗi bắt đúng.
- **Thử lừa verifier:** `attacks.py` có 19 đòn, như lịch rỗng, lớp bịa, `thu: true`, hai khối JSON,
  JSON lồng sâu. Lỗ tìm được: verifier v1 mất khoảng 4 giây cho một chuỗi 100 KB toàn dấu `{`, do thư
  viện `json` quét lại văn bản mỗi lần giải mã lỗi. Đã vá ở v2 bằng giới hạn 20.000 ký tự. v2 đúng
  kỳ vọng ở 19/19 đòn. Cũng tìm ra và sửa một lỗi trong chính bộ thử lừa (đòn `ca = true` không áp
  dụng được ở 6 đề nên báo PASS giả).
- **Dataset:** pilot 4 lần để chốt prompt và độ khó (qwen2.5:1.5b và 3b). Sau đó chạy qwen2.5:3b trên
  30 đề × 6 lượt = 180 lượt. 61 lượt PASS, bỏ trùng còn 40 mẫu. Lỗi chính của các lượt bị loại là
  `TEACHER_BUSY` (91/119) và `CAPACITY` (86/119).
- **AI coding assistant:** code, prompt và README được viết với sự hỗ trợ của Claude Code.

### Bằng chứng

- Commit: `76af603` (code, verifier, thử lừa, pilot), `2a8ee40` (lượt chạy 3b, dataset, README).
- Tính lại số liệu: `cd lab19_tkb && python test_verify.py && python attacks.py && python stats.py`.
  Lệnh cuối in ra 180 lượt, 61 PASS, 40 mẫu giữ lại (khớp `data/stats.md`).
- qwen2.5:7b không chạy được trên máy GTX 1050 Ti 4 GB nên giao cho Tân chạy trên máy khác (xem mục DuongMinhTan).

## DuongMinhTan-2A202603464

### Phần việc phụ trách

Phần 2 (sinh, chấm, lọc): chạy qwen2.5:7b trên cùng bộ 30 đề theo `lab19_tkb/HANDOFF_TAN.md`, chấm
lại bằng `stats.py` và đưa số liệu 7b vào README. File: `lab19_tkb/data/runs_qwen2.5-7b.jsonl`, cập
nhật `data/kept.jsonl`, `data/rejected_samples.jsonl`, `data/stats.md`, `README.md`.

### Đóng góp cụ thể

- **Chạy model:** qwen2.5:7b qua Ollama trên RTX 3050 Laptop 4 GB (một phần trên CPU), chạy thử 1 lượt
  để đo tốc độ rồi chạy thật 30 đề × 6 lượt = 180 lượt, trung bình 19.3 giây/lượt. Không sửa
  `gen.py`, `prompt.py` hay `data/instances.jsonl`, nên dùng đúng bộ đề `g2-de-0000` … `g2-kho-0009`
  như lượt chạy 3b.
- **Dataset:** 75/180 lượt PASS (de 60/60, vua 12/60, kho 3/60). Bỏ trùng còn 34 mẫu (23 de, 8 vua,
  3 kho, từ 15 đề), không mẫu nào trùng lời giải cài sẵn. Gộp với 3b được 74 mẫu, phủ 17/30 đề.
- **Vì sao loại:** 105 lượt FAIL, chủ yếu `CAPACITY` (93 lượt). `TEACHER_BUSY` chỉ còn 25 lượt (3b: 91),
  nên model lớn hơn tránh giờ bận tốt hơn nhưng vẫn xếp lớp đông vào phòng nhỏ.
- **Giới hạn tìm thêm:** `stats.py` bỏ trùng trong từng model, nên 1 lịch xuất hiện ở cả 3b và 7b.
  Đã ghi trong README (bỏ trùng toàn bộ còn 73 mẫu).
- **AI coding assistant:** chạy lệnh, kiểm số liệu và sửa README với sự hỗ trợ của Claude Code.

### Bằng chứng

- Commit: `815f431` (lượt chạy 7b, dataset, README, TEAM.md).
- File log thô: `lab19_tkb/data/runs_qwen2.5-7b.jsonl` (180 dòng, mỗi dòng có prompt, output, seed, thời gian).
- Tính lại số liệu: `cd lab19_tkb && python stats.py`. Phần qwen2.5:7b in ra 180 lượt, 75 PASS,
  34 mẫu giữ lại; tổng dataset 74 mẫu (khớp `data/stats.md` và README).
- Chạy lại lượt sinh (cần Ollama): `python run.py --model qwen2.5:7b --n 10 --k 6 --out data/runs_qwen2.5-7b.jsonl --instances data/instances.jsonl`.

## HoVaTen-MSSV

### Phần việc phụ trách

Phần 1 (environment, verifier) hay phần 2 (sinh, chấm, lọc), và file nào.

### Đóng góp cụ thể

Task làm gì và verifier kiểm điều kiện nào. Ca đã thử lừa: verifier chấm gì, vá thế nào nếu lách được. Nếu phụ trách dataset: sinh bao nhiêu, giữ bao nhiêu, vì sao loại. Nếu dùng AI coding assistant, ghi một dòng ở đây và trong README.

### Bằng chứng

Đường dẫn file hoặc mã commit. Một lệnh hoặc một lần chạy người khác tính lại được (số sinh, số giữ, số loại). Phần chưa chạy: ghi đúng tình trạng trong mục này và trong README.
