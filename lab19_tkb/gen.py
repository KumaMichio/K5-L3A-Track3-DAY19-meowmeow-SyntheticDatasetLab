"""Sinh đề xếp thời khoá biểu có lời giải cài sẵn (planted solution).

Mọi đề đều giải được: trước tiên gán ngẫu nhiên một lịch hợp lệ, sau đó mới thêm
ràng buộc "giáo viên bận" vào những khung giờ mà lịch đó không dùng cho giáo viên ấy.
Cùng seed -> cùng đề.
"""
import argparse
import json
import random

CAS = [1, 2, 3, 4]
DAYS_ALL = [2, 3, 4, 5, 6]

# GEN_VERSION 1 (chỉ dùng cho pilot, xem data/pilot_*):
#   de 4 lớp/2 busy, vua 6 lớp/5 busy, kho 8 lớp/9 busy -> qwen2.5 1.5b và 3b đều PASS ~0 ở vua/kho.
# GEN_VERSION 2: hạ độ khó. "small_rooms": có phòng nhỏ hơn 50 chỗ (ràng buộc sức chứa có tác dụng).
GEN_VERSION = 2
LEVELS = {
    "de":  dict(n_classes=3, n_days=2, n_teachers=2, n_rooms=2, n_busy=1, small_rooms=False),
    "vua": dict(n_classes=4, n_days=2, n_teachers=2, n_rooms=2, n_busy=2, small_rooms=True),
    "kho": dict(n_classes=6, n_days=2, n_teachers=3, n_rooms=2, n_busy=4, small_rooms=True),
}

TEACHER_NAMES = ["Cô Lan", "Thầy Minh", "Cô Hoa", "Thầy Nam", "Cô Mai", "Thầy Tùng"]
ROOM_CAPS = [25, 30, 35, 40, 45]
LEVEL_SEED_BASE = {"de": 1000, "vua": 2000, "kho": 3000}


def make_instance(level: str, idx: int) -> dict:
    cfg = LEVELS[level]
    seed = LEVEL_SEED_BASE[level] + idx
    rng = random.Random(seed)
    for _attempt in range(1000):
        days = sorted(rng.sample(DAYS_ALL, cfg["n_days"]))
        slots = [(d, c) for d in days for c in CAS]
        teachers = rng.sample(TEACHER_NAMES, cfg["n_teachers"])
        # Một phòng lớn (50 chỗ) để mọi lớp đều có chỗ, các phòng còn lại nhỏ hơn.
        rooms = [{"phong": "P101", "suc_chua": 50}]
        for i in range(1, cfg["n_rooms"]):
            cap = rng.choice(ROOM_CAPS) if cfg["small_rooms"] else 50
            rooms.append({"phong": f"P1{i + 1:02d}", "suc_chua": cap})
        rng.shuffle(rooms)
        classes = []
        for i in range(cfg["n_classes"]):
            classes.append({
                "lop": f"L{i + 1}",
                "giao_vien": teachers[i % len(teachers)],
                "si_so": rng.randint(20, 50),
            })

        planted = _plant(rng, classes, rooms, slots)
        if planted is None:
            continue
        busy = _add_busy(rng, planted, classes, teachers, slots, cfg["n_busy"])
        if busy is None:
            continue
        return {
            "id": f"g{GEN_VERSION}-{level}-{idx:04d}",
            "level": level,
            "seed": seed,
            "days": days,
            "cas": CAS,
            "rooms": sorted(rooms, key=lambda r: r["phong"]),
            "teachers": teachers,
            "classes": classes,
            "busy": busy,
            "planted": planted,
        }
    raise RuntimeError(f"cannot generate {level} {idx}")


def _plant(rng, classes, rooms, slots):
    used_room, used_teacher, out = set(), set(), []
    order = classes[:]
    rng.shuffle(order)
    for cl in order:
        cands = [
            (d, c, r["phong"])
            for (d, c) in slots
            for r in rooms
            if (d, c, r["phong"]) not in used_room
            and (d, c, cl["giao_vien"]) not in used_teacher
            and r["suc_chua"] >= cl["si_so"]
        ]
        if not cands:
            return None
        d, c, p = rng.choice(cands)
        used_room.add((d, c, p))
        used_teacher.add((d, c, cl["giao_vien"]))
        out.append({"lop": cl["lop"], "thu": d, "ca": c, "phong": p})
    return sorted(out, key=lambda e: int(e["lop"][1:]))


def _add_busy(rng, planted, classes, teachers, slots, n_busy):
    teacher_of = {c["lop"]: c["giao_vien"] for c in classes}
    used = {(teacher_of[e["lop"]], e["thu"], e["ca"]) for e in planted}
    free = [(t, d, c) for t in teachers for (d, c) in slots if (t, d, c) not in used]
    if len(free) < n_busy:
        return None
    picked = rng.sample(free, n_busy)
    picked.sort(key=lambda x: (teachers.index(x[0]), x[1], x[2]))
    return [{"giao_vien": t, "thu": d, "ca": c} for (t, d, c) in picked]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=10, help="số đề mỗi mức")
    ap.add_argument("--levels", default="de,vua,kho")
    ap.add_argument("--out", default="data/instances.jsonl")
    a = ap.parse_args()
    with open(a.out, "w", encoding="utf-8") as f:
        for lv in a.levels.split(","):
            for i in range(a.n):
                f.write(json.dumps(make_instance(lv, i), ensure_ascii=False) + "\n")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
