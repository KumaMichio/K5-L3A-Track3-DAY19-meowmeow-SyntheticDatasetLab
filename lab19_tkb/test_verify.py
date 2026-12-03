"""Test verifier. Chạy: python test_verify.py  (hoặc pytest)."""
import copy
import json

from gen import LEVELS, make_instance
from verify import verify


def dump(lich):
    return json.dumps({"lich": lich}, ensure_ascii=False)


def instances(n=100):
    out = []
    for lv in LEVELS:
        out += [make_instance(lv, i) for i in range(n)]
    return out


def test_planted_all_pass():
    for inst in instances():
        ok, codes = verify(inst, dump(inst["planted"]))
        assert ok, (inst["id"], codes)


def test_other_valid_schedule_passes():
    # Đổi tên phòng không cần; thay vào đó hoán đổi thứ tự entry và thêm key thừa: vẫn PASS.
    inst = make_instance("vua", 0)
    lich = [dict(e, ghi_chu="x") for e in reversed(inst["planted"])]
    assert verify(inst, "Đây là lịch:\n```json\n" + dump(lich) + "\n```")[0]


def test_solver_alternative_solution_passes():
    # Tìm một lời giải hợp lệ khác lời giải cài sẵn bằng vét cạn, verifier vẫn phải PASS.
    inst = make_instance("de", 3)
    rooms = {r["phong"]: r["suc_chua"] for r in inst["rooms"]}
    busy = {(b["giao_vien"], b["thu"], b["ca"]) for b in inst["busy"]}
    slots = [(d, c, p) for d in inst["days"] for c in inst["cas"] for p in rooms]
    planted = {(e["lop"], e["thu"], e["ca"], e["phong"]) for e in inst["planted"]}

    def solve(i, used, acc):
        if i == len(inst["classes"]):
            if set(acc) != planted:
                return acc
            return None
        cl = inst["classes"][i]
        for d, c, p in slots:
            if (d, c, p) in used or (d, c, cl["giao_vien"]) in used or (cl["giao_vien"], d, c) in busy:
                continue
            if cl["si_so"] > rooms[p]:
                continue
            r = solve(i + 1, used | {(d, c, p), (d, c, cl["giao_vien"])}, acc + [(cl["lop"], d, c, p)])
            if r:
                return r
        return None

    sol = solve(0, frozenset(), [])
    assert sol is not None
    lich = [{"lop": l, "thu": d, "ca": c, "phong": p} for l, d, c, p in sol]
    assert verify(inst, dump(lich)) == (True, [])


def _mutate(inst, fn):
    lich = copy.deepcopy(inst["planted"])
    fn(lich, inst)
    return verify(inst, dump(lich))


def test_each_code():
    inst = make_instance("kho", 0)
    teacher_of = {c["lop"]: c["giao_vien"] for c in inst["classes"]}
    size_of = {c["lop"]: c["si_so"] for c in inst["classes"]}
    rooms = {r["phong"]: r["suc_chua"] for r in inst["rooms"]}

    assert verify(inst, "không có json") == (False, ["PARSE"])
    assert verify(inst, '{"lich": "abc"}') == (False, ["SCHEMA"])
    assert verify(inst, '{"lich": [{"lop": "L1", "thu": "2", "ca": 1, "phong": "P101"}]}') == (False, ["SCHEMA"])
    assert "UNKNOWN_CLASS" in _mutate(inst, lambda l, i: l.append({**l[0], "lop": "L99", "thu": 6 if 6 not in i["days"] else 2}))[1]
    assert "UNKNOWN_ROOM" in _mutate(inst, lambda l, i: l[0].update(phong="P999"))[1]
    assert "BAD_SLOT" in _mutate(inst, lambda l, i: l[0].update(ca=9))[1]
    assert _mutate(inst, lambda l, i: l.pop())[1] == ["MISSING_CLASS"]
    assert "DUPLICATE_CLASS" in _mutate(inst, lambda l, i: l.append(dict(l[0])))[1]

    # ROOM_CLASH: đưa lớp 2 vào đúng phòng + khung giờ của lớp 1.
    def clash_room(l, i):
        l[1].update(thu=l[0]["thu"], ca=l[0]["ca"], phong=l[0]["phong"])
    assert "ROOM_CLASH" in _mutate(inst, clash_room)[1]

    # TEACHER_CLASH: hai lớp cùng giáo viên, cùng khung, khác phòng.
    a, b = [e for e in inst["planted"] if teacher_of[e["lop"]] == teacher_of[inst["planted"][0]["lop"]]][:2]
    other_room = [p for p in rooms if p != a["phong"]][0]

    def clash_teacher(l, i):
        for e in l:
            if e["lop"] == b["lop"]:
                e.update(thu=a["thu"], ca=a["ca"], phong=other_room)
    assert "TEACHER_CLASH" in _mutate(inst, clash_teacher)[1]

    # CAPACITY: lớp lớn nhất vào phòng nhỏ nhất (chọn đề mà lớp lớn nhất không vừa phòng nhỏ nhất).
    for j in range(100):
        inst = make_instance("kho", j)
        size_of = {c["lop"]: c["si_so"] for c in inst["classes"]}
        rooms = {r["phong"]: r["suc_chua"] for r in inst["rooms"]}
        big, small = max(size_of, key=size_of.get), min(rooms, key=rooms.get)
        if size_of[big] > rooms[small]:
            break
    assert size_of[big] > rooms[small]
    assert "CAPACITY" in _mutate(inst, lambda l, i: [e.update(phong=small) for e in l if e["lop"] == big])[1]

    # TEACHER_BUSY: xếp một lớp vào khung giờ giáo viên của nó bận.
    bz = inst["busy"][0]
    victim = next(c["lop"] for c in inst["classes"] if c["giao_vien"] == bz["giao_vien"])
    assert "TEACHER_BUSY" in _mutate(inst, lambda l, i: [e.update(thu=bz["thu"], ca=bz["ca"]) for e in l if e["lop"] == victim])[1]


if __name__ == "__main__":
    n = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            n += 1
            print("ok", name)
    print(f"{n} tests passed")
