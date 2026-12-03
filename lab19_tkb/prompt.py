"""Dựng prompt tiếng Việt từ một đề. Lời giải cài sẵn KHÔNG bao giờ được đưa vào prompt.

PROMPT_VERSION 1: bản đầu (pilot: qwen2.5:1.5b PASS 0/12, hay trả mảng trần, dùng thứ ngoài đề,
                  xếp một lớp nhiều lần).
PROMPT_VERSION 2: nói rõ số phần tử, mỗi lớp đúng 1 lần, chỉ được dùng thứ nào, bắt buộc key "lich".
"""

PROMPT_VERSION = 2


def build_prompt(inst: dict) -> str:
    n = len(inst["classes"])
    days = ", ".join(str(d) for d in inst["days"])
    cas = ", ".join(str(c) for c in inst["cas"])
    rooms = "\n".join(f"- {r['phong']}: {r['suc_chua']} chỗ" for r in inst["rooms"])
    classes = "\n".join(
        f"- {c['lop']}: giáo viên {c['giao_vien']}, {c['si_so']} học sinh" for c in inst["classes"]
    )
    busy = "\n".join(f"- {b['giao_vien']} bận thứ {b['thu']} ca {b['ca']}" for b in inst["busy"]) or "- (không có)"
    names = ", ".join(c["lop"] for c in inst["classes"])
    return f"""Bạn là trợ lý xếp thời khoá biểu cho một trường học.

Chỉ được xếp vào thứ {days} (không dùng thứ khác). Mỗi thứ có các ca: {cas}.

Phòng học:
{rooms}

Có {n} lớp, mỗi lớp học đúng 1 buổi:
{classes}

Giáo viên bận (không được xếp lớp của giáo viên đó vào lúc này):
{busy}

Luật bắt buộc:
1. Mỗi lớp {names} xuất hiện đúng 1 lần. Lịch có đúng {n} phần tử.
2. Hai lớp không được học cùng phòng vào cùng thứ và cùng ca.
3. Một giáo viên không được dạy hai lớp vào cùng thứ và cùng ca.
4. Sĩ số lớp không được vượt quá số chỗ của phòng.
5. Không xếp lớp vào thứ và ca mà giáo viên của lớp đó bận.

Trả lời CHỈ bằng một đối tượng JSON có key "lich" như mẫu (thu và ca là số nguyên):
{{"lich": [{{"lop": "L1", "thu": {inst['days'][0]}, "ca": 1, "phong": "{inst['rooms'][0]['phong']}"}}, ...]}}"""
