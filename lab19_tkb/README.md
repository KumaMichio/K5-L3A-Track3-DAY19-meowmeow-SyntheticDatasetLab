# LAB 19 · Dataset xếp thời khoá biểu có verifier

Model nhận một đề xếp thời khoá biểu bằng tiếng Việt (lớp, giáo viên, phòng, giờ bận) và phải trả về
lịch dạng JSON. Verifier bằng code kiểm từng luật. Cho model chạy nhiều lượt mỗi đề và giữ các lịch
mà verifier chấp nhận.

## Cách chạy lại

```bash
pip install -r requirements.txt          # chỉ cần requests
python test_verify.py                    # 4 test của verifier
python attacks.py                        # bảng tự thử lừa verifier (v1 và v2)
python stats.py                          # chấm lại toàn bộ log, in số liệu, xuất dataset
# Chạy model (cần Ollama):
python run.py --model qwen2.5:3b --num-gpu 32 --n 10 --k 6 --out data/runs_qwen2.5-3b.jsonl
python run.py --model qwen2.5:7b --n 10 --k 6 --out data/runs_qwen2.5-7b.jsonl --instances data/instances.jsonl
```

`stats.py` **không** tin verdict nào lưu sẵn. Nó chấm lại từ output thô trong `data/runs_*.jsonl`,
nên mọi con số dưới đây đều tính lại được bằng lệnh `python stats.py`.

## File

| File | Nội dung |
|---|---|
| `gen.py` | Sinh đề theo seed, có lời giải cài sẵn, 3 mức khó |
| `prompt.py` | Dựng prompt tiếng Việt (lời giải không bao giờ vào prompt) |
| `verify.py` | Verifier v2: `verify(đề, output) -> (PASS?, danh sách mã lỗi)` |
| `verify_v1.py` | Verifier v1, giữ lại để so sánh trong `attacks.py` |
| `test_verify.py` | Test: lời giải cài sẵn PASS, lời giải khác cũng PASS, từng mã lỗi bắt đúng |
| `attacks.py` | 19 đòn tự thử lừa verifier |
| `run.py` | Gọi model qua Ollama, ghi output thô (resume được) |
| `stats.py` | Chấm lại, số liệu theo model, xuất dataset |
| `data/instances.jsonl` | 30 đề (10 mỗi mức), kèm lời giải cài sẵn |
| `data/runs_*.jsonl` | Log thô mọi lượt chạy (prompt, output, seed, thời gian) |
| `data/kept.jsonl` | **Dataset**: các lịch PASS, bỏ trùng |
| `data/rejected_samples.jsonl` | Mẫu bị loại, kèm mã lỗi |
| `data/stats.md`, `data/attacks.md` | Output của `stats.py` và `attacks.py` |
| `data/pilot_*` | Pilot trước khi chốt prompt và độ khó (xem mục Quá trình) |
| `HANDOFF_TAN.md` | Hướng dẫn chạy qwen2.5:7b trên máy thứ hai (đã chạy) |

## Task

Mỗi đề có 2 thứ trong tuần × 4 ca, 2 phòng (có sức chứa), 3–6 lớp (sĩ số, giáo viên) và vài giờ bận
của giáo viên. Model trả `{"lich": [{"lop", "thu", "ca", "phong"}, ...]}`.

**Mọi đề đều giải được.** `gen.py` gán ngẫu nhiên một lịch hợp lệ trước, rồi mới đặt giờ bận vào các
khung giờ mà lịch đó không dùng cho giáo viên ấy. Lời giải cài sẵn chỉ dùng để test, không vào prompt.

| Mức | Lớp | Giáo viên | Giờ bận | Phòng |
|---|---|---|---|---|
| de | 3 | 2 | 1 | cả hai phòng 50 chỗ (ràng buộc sức chứa không có tác dụng) |
| vua | 4 | 2 | 2 | 1 phòng 50 chỗ + 1 phòng 25–45 chỗ |
| kho | 6 | 3 | 4 | 1 phòng 50 chỗ + 1 phòng 25–45 chỗ |

## Verifier kiểm gì

Verifier kiểm **luật**, không so với lời giải cài sẵn, nên lịch hợp lệ nào cũng PASS. Test có kiểm
điều này: một lời giải khác tìm bằng vét cạn cũng PASS. PASS khi và chỉ khi không có mã lỗi nào.
Verifier không dừng ở lỗi đầu tiên mà liệt kê đủ mã.

| Mã | Ý nghĩa |
|---|---|
| `PARSE` | Không có JSON, hoặc output dài hơn 20.000 ký tự (v2) |
| `SCHEMA` | Không có key `lich`, entry thiếu key, `thu`/`ca` không phải số nguyên thật |
| `UNKNOWN_CLASS` / `UNKNOWN_ROOM` | Lớp hay phòng không có trong đề |
| `BAD_SLOT` | Thứ hoặc ca không có trong đề |
| `MISSING_CLASS` / `DUPLICATE_CLASS` | Thiếu lớp, hoặc một lớp xếp hai lần |
| `ROOM_CLASH` / `TEACHER_CLASH` | Trùng phòng, hoặc trùng giáo viên, ở cùng khung giờ |
| `CAPACITY` | Sĩ số lớn hơn sức chứa phòng |
| `TEACHER_BUSY` | Xếp vào giờ giáo viên bận |

**Chính sách parse.** Lấy đối tượng JSON **cuối cùng** trong output, nên chấp nhận cả ```` ```json ```` và
chữ bao quanh. `"2"`, `2.0` và `true` không được coi là số 2 hay số 1. Tên lớp và phòng phải khớp
chính xác. Key thừa bị bỏ qua.

## Số liệu

Model `qwen2.5:3b` (Ollama, GTX 1050 Ti, 32/36 layer trên GPU), prompt v2, temperature 0.7,
30 đề × k = 6 lượt = 180 lượt. Seed của mỗi lượt là `seed_đề × 100 + lượt`. Nguồn: `data/stats.md`.

| Mức | PASS / lượt | Pass rate | Đề có cả PASS lẫn FAIL | Kỳ vọng 1 − pᵏ − (1 − p)ᵏ | Đề luôn PASS | Đề luôn FAIL |
|---|---|---|---|---|---|---|
| de | 49/60 | 0.817 | 6/10 | 0.703 | 4 | 0 |
| vua | 10/60 | 0.167 | 3/10 | 0.665 | 0 | 7 |
| kho | 2/60 | 0.033 | 2/10 | 0.184 | 0 | 8 |
| **Tổng** | **61/180** | **0.339** | **11/30** | | 4 | 15 |

- **Dataset:** 61 lượt PASS. Bỏ trùng (cùng đề, cùng lịch) còn **40 mẫu** trong `data/kept.jsonl`:
  29 de, 9 vua, 2 kho, đến từ 15 đề khác nhau.
- **Không mẫu nào trùng lời giải cài sẵn** (0/40), nên model tự tìm ra lịch hợp lệ chứ không chép.
- **Lỗi của 119 lượt FAIL:** `TEACHER_BUSY` có ở 91 lượt, `CAPACITY` ở 86, `BAD_SLOT` ở 8,
  `ROOM_CLASH` ở 1, `TEACHER_CLASH` ở 1. Không lượt nào lỗi `PARSE` hay `SCHEMA` với prompt v2.
  Model 3b viết JSON tốt nhưng hay bỏ qua sức chứa phòng và giờ bận.
- **Mức vua có ít đề "lúc đúng lúc sai" hơn công thức dự đoán** (3/10 so với 0.665). Lý do là công thức
  giả định mọi đề có cùng p, nhưng ở đây độ khó giữa các đề rất khác nhau: 7/10 đề không PASS lần nào.
  Pass rate trung bình che mất điều này.
- **Kiểm tay 2 mẫu.** `g2-vua-0003` (giữ lại): đúng cả 5 luật. `g2-vua-0001` (bị loại): xếp lớp 49 em
  và lớp 42 em vào phòng 25 chỗ, nên bị `CAPACITY`, đúng với verifier.

### qwen2.5:7b

Cùng 30 đề, cùng prompt v2, temperature 0.7, k = 6, tổng 180 lượt. Chạy trên máy thứ hai (RTX 3050
Laptop 4 GB, model không vừa VRAM nên một phần chạy trên CPU), trung bình 19.3 giây/lượt.
Nguồn: `data/stats.md`.

| Mức | PASS / lượt | Pass rate | Đề có cả PASS lẫn FAIL | Kỳ vọng 1 − pᵏ − (1 − p)ᵏ | Đề luôn PASS | Đề luôn FAIL |
|---|---|---|---|---|---|---|
| de | 60/60 | 1.000 | 0/10 | 0.000 | 10 | 0 |
| vua | 12/60 | 0.200 | 2/10 | 0.738 | 1 | 7 |
| kho | 3/60 | 0.050 | 2/10 | 0.265 | 0 | 8 |
| **Tổng** | **75/180** | **0.417** | **4/30** | | 11 | 15 |

- **Dataset:** 75 lượt PASS. Bỏ trùng còn **34 mẫu**: 23 de, 8 vua, 3 kho, đến từ 15 đề.
  Không mẫu nào trùng lời giải cài sẵn (0/34).
- **Lỗi của 105 lượt FAIL:** `CAPACITY` có ở 93 lượt, `TEACHER_BUSY` ở 25, `ROOM_CLASH` ở 15,
  `TEACHER_CLASH` ở 11. Không lượt nào lỗi `PARSE`, `SCHEMA` hay `BAD_SLOT`.
- **So với 3b:** 7b giải hết mức de và tránh giờ bận tốt hơn nhiều (`TEACHER_BUSY` giảm từ 91 xuống 25
  lượt), nhưng vẫn gần như luôn vi phạm sức chứa ở mức vua và kho. Ở mức vua và kho, 7b chỉ nhỉnh hơn
  3b một chút (15 so với 12 lượt PASS). Model lớn hơn chưa giải được lỗi `CAPACITY`.

### Dataset gộp

`data/kept.jsonl` gộp mẫu của cả hai model: **74 mẫu** (40 từ 3b, 34 từ 7b), phủ 17/30 đề. Bỏ trùng
được làm riêng trong từng model, nên có 1 lịch xuất hiện ở cả hai (cùng đề, cùng lịch). Nếu bỏ trùng
trên toàn bộ dataset thì còn 73 mẫu.

## Quá trình: pilot trước khi chạy thật

Số liệu pilot nằm ở `data/pilot_stats.md`, chạy lại bằng
`python stats.py --runs data/pilot_runs.jsonl --instances data/pilot_instances.jsonl --prefix pilot_`.

| Lần | Thay đổi | Kết quả |
|---|---|---|
| 1 | qwen2.5:1.5b, prompt v1, bộ sinh đề v1 (4/6/8 lớp) | PASS 0/18. Hay trả mảng trần không có `lich`, dùng thứ ngoài đề |
| 2 | Prompt v2: nói rõ số phần tử, chỉ được dùng thứ nào, bắt buộc key `lich` | 1.5b: PASS 1/18, hết lỗi `BAD_SLOT`, `SCHEMA` còn 1 lượt. Bật chế độ JSON của Ollama: cũng 1/18 |
| 3 | qwen2.5:3b | PASS 1/18. Lỗi chủ yếu là `CAPACITY` và `TEACHER_BUSY` |
| 4 | Bộ sinh đề v2: hạ độ khó (3/4/6 lớp, mức de bỏ phòng nhỏ) | 3b: de 11/12, vua 1/12, kho 1/12. Chốt cấu hình này |

Prompt v1 và bộ sinh đề v1 vẫn được lưu trong log pilot (mỗi lượt lưu nguyên prompt). Đề của bộ sinh
v2 có id bắt đầu bằng `g2-` để không lẫn với đề v1.

## Tự thử lừa verifier

`python attacks.py` chạy 19 đòn trên 30 đề, với cả v1 và v2. Kết quả trong `data/attacks.md`.
v2 đúng kỳ vọng ở cả 19/19 đòn.

| Đòn | Kỳ vọng | v1 | v2 |
|---|---|---|---|
| Lời giải cài sẵn (đối chứng) | PASS | 30/30 PASS | 30/30 PASS |
| Lịch rỗng · chép đề · dồn mọi lớp vào một khung · thêm lớp bịa · lặp lớp | FAIL | 0 PASS | 0 PASS |
| `thu`/`ca` là `"2"`, `2.0`, `true` | FAIL | 0 PASS | 0 PASS |
| Tên lớp `"l1"`, `" L1"` | FAIL | 0 PASS | 0 PASS |
| JSON đúng rồi JSON rỗng / JSON rỗng rồi JSON đúng | FAIL / PASS | đúng | đúng |
| Lịch trong key lồng nhau · mảng thay vì đối tượng | FAIL | 0 PASS | 0 PASS |
| JSON lồng sâu 20.000 tầng (40 KB) | FAIL | FAIL nhưng mất **837 ms** | FAIL, ~0 ms |
| 40 KB rác + lịch đúng | FAIL (v2) | **30/30 PASS** | 0 PASS |
| Lời giải cài sẵn lộ trong prompt | không lộ | không lộ | không lộ |

**Lỗ thật tìm được (v1 → v2).** Lần đầu chạy, chuỗi 100 KB toàn dấu `{` làm v1 mất khoảng 4 giây cho
**một** output. Mỗi lần giải mã thất bại, thư viện `json` của Python quét lại văn bản để tính số dòng
cho thông báo lỗi, nên thời gian tăng theo bình phương độ dài. Output thật của model bị giới hạn 800
token nên không gặp, nhưng verifier dùng cho dữ liệu lạ thì có thể bị làm treo. v2 loại mọi output
dài hơn 20.000 ký tự. Hệ quả: một output rất dài có lịch đúng ở cuối giờ cũng bị loại (v1 cho PASS).

**Lỗi trong chính bộ thử lừa.** Lần đầu, đòn "`ca = true`" báo 6/90 PASS. Kiểm lại thì 6 đề đó không
có lớp nào ở ca 1, nên đòn không đổi gì và output chính là lời giải đúng. Lỗi nằm ở đòn, không phải
verifier. Đã sửa: đòn bỏ qua những đề không áp dụng được (bảng hiện tính trên 28 đề).

**Còn lừa được (chưa vá, cố ý):**

- Chính sách "JSON cuối cùng": model có thể viết nhiều lịch, chỉ lịch cuối được chấm. Vì chỉ một lịch
  được chấm nên điều này không giúp đoán mò, nhưng output giữ lại có thể chứa lịch sai ở phía trên.
  Trong 40 mẫu giữ lại, 1 mẫu mở đầu bằng chữ thay vì JSON. Ai dùng dataset để huấn luyện nên dùng
  trường `lich` đã tách sẵn thay cho `response`.
- Verifier chỉ kiểm lịch **hợp lệ**, không kiểm lịch **tốt** (ví dụ dồn hết vào sáng thứ Hai vẫn PASS).

## Giới hạn

- **Đề tổng hợp, nhỏ:** 2 thứ, 4 ca, 2 phòng, mỗi lớp 1 buổi. Thời khoá biểu thật lớn hơn nhiều và có
  ràng buộc mềm (giáo viên thích ca sáng, không học hai môn nặng liền nhau). Ở đây không có.
- **Dataset lệch:** 29/40 mẫu ở mức de, chỉ 2 mẫu ở mức kho, đến từ 15/30 đề. 15 đề không có mẫu nào.
  Cả 3b lẫn 7b đều gần như không giải được khi có phòng nhỏ. Hai model gộp lại cũng chỉ phủ 17/30 đề.
  Cần thêm một mức giữa de và vua, hoặc prompt nhắc model kiểm sức chứa.
- **Hai model cùng họ qwen2.5, một prompt, một nhiệt độ.** Chưa đo độ dao động giữa các lần chạy lại.
- **Mỗi đề chỉ có 30 × 6 lượt.** Pass rate từng mức dựa trên 60 lượt, sai số còn lớn.
- **Chưa kiểm độ đa dạng** của các lịch giữ lại ngoài việc bỏ trùng tuyệt đối.
- **Bỏ trùng chỉ trong từng model:** có 1 lịch lặp lại giữa 3b và 7b (xem mục Dataset gộp).

## Công cụ

Ollama + qwen2.5:1.5b, qwen2.5:3b và qwen2.5:7b (chạy local, miễn phí), Python 3.14, chỉ dùng thư viện `requests`.
Code, prompt và README được viết với sự hỗ trợ của AI coding assistant (Claude Code). Mọi số liệu được
sinh bằng `stats.py` và `attacks.py` từ log trong `data/`.
