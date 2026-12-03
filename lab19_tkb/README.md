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
| `HANDOFF_TAN.md` | Hướng dẫn chạy thêm qwen2.5:7b trên máy khác |

<!-- NUMBERS -->
