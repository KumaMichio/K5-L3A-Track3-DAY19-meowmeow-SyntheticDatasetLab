# Việc cho Tân: chạy model lớn hơn (qwen2.5:7b)

Máy chính (GTX 1050 Ti, 4 GB) chỉ chạy được tới qwen2.5:3b. Với 3b, mức `de` gần như luôn PASS
còn `vua` và `kho` gần như luôn FAIL (model hay quên kiểm sức chứa phòng). Cần một model lớn hơn để
có số liệu ở giữa. Tân chỉ cần **chạy model và gửi lại một file log**. Không sửa code, không chấm điểm:
`stats.py` trên máy chính sẽ chấm lại mọi thứ.

## Cần gì

- Ollama: https://ollama.com/download
- Python 3.10+ và `pip install requests`
- qwen2.5:7b cần khoảng 5–6 GB VRAM. Không đủ thì vẫn chạy được (một phần trên CPU), chỉ chậm hơn.

## Các bước

```bash
git pull                      # lấy thư mục lab19_tkb mới nhất
cd lab19_tkb
ollama pull qwen2.5:7b

# 1) Thử 1 lượt để đo tốc độ (ghi vào file nháp, không lẫn với log thật)
python run.py --model qwen2.5:7b --n 1 --k 1 --levels de --out data/tmp_speedtest.jsonl --instances data/tmp_instances.jsonl

# 2) Chạy thật: 30 đề x 6 lượt = 180 lượt, cùng bộ đề với máy chính
python run.py --model qwen2.5:7b --n 10 --k 6 --out data/runs_qwen2.5-7b.jsonl --instances data/instances.jsonl
```

- Thời gian ≈ 180 × (số giây ở bước 1). Bị ngắt giữa chừng thì chạy lại đúng lệnh ở bước 2: các lượt đã có sẽ được bỏ qua.
- Nếu Ollama báo lỗi 500 / "device lost" khi nạp model: thêm `--num-gpu 20` (đưa ít layer lên GPU hơn). Tham số này chỉ ảnh hưởng tốc độ.
- **Không sửa** `gen.py`, `prompt.py`, `data/instances.jsonl`. Đề sinh theo seed nên hai máy có cùng bộ đề (`g2-de-0000` … `g2-kho-0009`).

## Gửi lại

Chỉ một file: `lab19_tkb/data/runs_qwen2.5-7b.jsonl`. Commit lên một nhánh riêng hoặc gửi file trực tiếp.

## Máy chính làm gì sau đó

Chép file vào `lab19_tkb/data/` rồi chạy `python stats.py`. Script tự đọc mọi file `data/runs_*.jsonl`,
in số liệu riêng cho từng model và gộp các lượt PASS của cả hai model vào `data/kept.jsonl`.
Cập nhật bảng số liệu trong README từ `data/stats.md`.
