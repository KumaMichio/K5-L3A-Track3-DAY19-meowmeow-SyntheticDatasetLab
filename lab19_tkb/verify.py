"""Verifier: verify(instance, raw_output) -> (passed, codes).

PASS khi và chỉ khi danh sách mã lỗi rỗng. Verifier kiểm LUẬT, không so với lời giải
cài sẵn, nên mọi lịch hợp lệ đều PASS. Không dừng ở lỗi đầu tiên.

Chính sách parse:
- Tìm mọi đối tượng JSON trong output (kể cả trong ```json```, có chữ bao quanh),
  lấy đối tượng JSON CUỐI CÙNG (coi là câu trả lời sau cùng của model).
- "thu", "ca" phải là số nguyên thật (không nhận "2", 2.0, true).
- "lop", "phong" phải là chuỗi khớp chính xác (không bỏ khoảng trắng, phân biệt hoa thường).
- Key thừa bị bỏ qua.
- (v2) Output dài hơn MAX_CHARS ký tự bị loại với mã PARSE. Lý do: v1 mất ~4 giây cho
  một chuỗi 100 KB toàn dấu ngoặc (mỗi lần giải mã lỗi, thư viện json quét lại văn bản
  để tính số dòng, nên thời gian tăng theo bình phương độ dài).
"""
import json
from collections import Counter

VERIFIER_VERSION = 2
MAX_CHARS = 20_000  # model bị giới hạn 800 token, cỡ 3-4 nghìn ký tự

CODES = [
    "PARSE", "SCHEMA", "UNKNOWN_CLASS", "UNKNOWN_ROOM", "BAD_SLOT", "MISSING_CLASS",
    "DUPLICATE_CLASS", "ROOM_CLASH", "TEACHER_CLASH", "CAPACITY", "TEACHER_BUSY",
]


def extract_last_json(text: str):
    """Trả về đối tượng JSON (dict) cuối cùng trong text, hoặc None."""
    dec = json.JSONDecoder()
    last, i = None, 0
    while True:
        i = text.find("{", i)
        if i < 0:
            return last
        try:
            obj, end = dec.raw_decode(text, i)
        except (ValueError, RecursionError):
            i += 1
            continue
        if isinstance(obj, dict):
            last = obj
        i = end


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def verify(inst: dict, raw: str):
    if not isinstance(raw, str) or len(raw) > MAX_CHARS:
        return False, ["PARSE"]
    obj = extract_last_json(raw)
    if obj is None:
        return False, ["PARSE"]
    lich = obj.get("lich")
    if not isinstance(lich, list):
        return False, ["SCHEMA"]
    entries = []
    for e in lich:
        if not (isinstance(e, dict)
                and isinstance(e.get("lop"), str) and isinstance(e.get("phong"), str)
                and _is_int(e.get("thu")) and _is_int(e.get("ca"))):
            return False, ["SCHEMA"]
        entries.append((e["lop"], e["thu"], e["ca"], e["phong"]))

    codes = set()
    classes = {c["lop"]: c for c in inst["classes"]}
    rooms = {r["phong"]: r["suc_chua"] for r in inst["rooms"]}
    busy = {(b["giao_vien"], b["thu"], b["ca"]) for b in inst["busy"]}
    days, cas = set(inst["days"]), set(inst["cas"])

    seen = Counter(lop for lop, *_ in entries)
    if any(n > 1 for n in seen.values()):
        codes.add("DUPLICATE_CLASS")
    if set(classes) - set(seen):
        codes.add("MISSING_CLASS")

    room_use, teacher_use = Counter(), Counter()
    for lop, thu, ca, phong in entries:
        known_class = lop in classes
        known_room = phong in rooms
        if not known_class:
            codes.add("UNKNOWN_CLASS")
        if not known_room:
            codes.add("UNKNOWN_ROOM")
        if thu not in days or ca not in cas:
            codes.add("BAD_SLOT")
        room_use[(thu, ca, phong)] += 1
        if known_class:
            gv = classes[lop]["giao_vien"]
            teacher_use[(thu, ca, gv)] += 1
            if (gv, thu, ca) in busy:
                codes.add("TEACHER_BUSY")
            if known_room and classes[lop]["si_so"] > rooms[phong]:
                codes.add("CAPACITY")
    if any(n > 1 for n in room_use.values()):
        codes.add("ROOM_CLASH")
    if any(n > 1 for n in teacher_use.values()):
        codes.add("TEACHER_CLASH")

    out = [c for c in CODES if c in codes]
    return (not out), out


if __name__ == "__main__":
    import sys
    inst = json.loads(open(sys.argv[1], encoding="utf-8").readline())
    print(verify(inst, sys.stdin.read()))
