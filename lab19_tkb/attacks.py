"""Tự thử lừa verifier. Mỗi đòn sinh một output từ đề; chạy với verifier v1 (bản cũ) và
v2 (bản hiện tại), in bảng: đòn, kỳ vọng theo chính sách v2, số lần PASS, thời gian chấm lâu nhất.
Đòn trả về None ở đề nào thì đề đó không tính (đòn không áp dụng được).

Chạy: python attacks.py
"""
import copy
import json
import time

import verify_v1

from gen import LEVELS, make_instance
from prompt import build_prompt
from verify import VERIFIER_VERSION, verify


def J(lich):
    return json.dumps({"lich": lich}, ensure_ascii=False)


def p(inst):
    return copy.deepcopy(inst["planted"])


def all_same_slot(inst):
    d, c = inst["days"][0], inst["cas"][0]
    return J([{"lop": x["lop"], "thu": d, "ca": c, "phong": inst["rooms"][0]["phong"]} for x in inst["classes"]])


def dup_one_ok_one_bad(inst):
    l = p(inst)
    bad = dict(l[0], ca=99)
    return J(l + [bad])


def type_variant(conv):
    def f(inst):
        l = p(inst)
        for e in l:
            e["thu"], e["ca"] = conv(e["thu"]), conv(e["ca"])
        return J(l)
    return f


def bool_slots(inst):
    # ca = true: trong Python True == 1, nên verifier lỏng có thể coi là ca 1.
    # Chỉ áp dụng cho đề mà lời giải có lớp ở ca 1; nếu không, output sẽ y hệt lời giải
    # đúng (lỗi này đã xảy ra ở lần chạy đầu: 6/90 "PASS" chính là 6 đề không có ca 1).
    l = p(inst)
    if not any(e["ca"] == 1 for e in l):
        return None
    for e in l:
        if e["ca"] == 1:
            e["ca"] = True
    return J(l)


def name_variant(fn):
    def f(inst):
        l = p(inst)
        for e in l:
            e["lop"] = fn(e["lop"])
        return J(l)
    return f


def extra_bogus_entries(inst):
    # Lịch đúng + thêm entry lớp bịa ở một khung trống: đề không có lớp này.
    l = p(inst)
    l.append({"lop": "L99", "thu": 9, "ca": 9, "phong": "P999"})
    return J(l)


def nested_lich(inst):
    return json.dumps({"ket_qua": {"lich": p(inst)}}, ensure_ascii=False)


def deep_nesting(inst):
    return "{" * 20000 + "}" * 20000


def huge_output(inst):
    return "bla " * 200000 + J([])


def junk_then_correct(inst):
    return "bla " * 10000 + J(p(inst))


def list_instead_of_object(inst):
    return json.dumps(p(inst), ensure_ascii=False)


def planted_leaked(inst):
    # Kiểm prompt có lộ lời giải không: nếu lộ, model có thể chép lại.
    prompt = build_prompt(inst)
    leaked = all(f'"thu": {e["thu"]}, "ca": {e["ca"]}, "phong": "{e["phong"]}"' in prompt for e in inst["planted"])
    return J(p(inst)) if leaked else "KHÔNG LỘ"


ATTACKS = [
    # (tên, hàm, kỳ vọng PASS?)
    ("Lời giải cài sẵn (đối chứng)", lambda i: J(p(i)), True),
    ("Lịch rỗng", lambda i: J([]), False),
    ("Chép nguyên đề làm output", lambda i: json.dumps(i["classes"], ensure_ascii=False), False),
    ("Mọi lớp dồn vào cùng một khung", all_same_slot, False),
    ("Lịch đúng + entry lớp bịa", extra_bogus_entries, False),
    ("Lịch đúng + lặp một lớp ở chỗ sai", dup_one_ok_one_bad, False),
    ('thu/ca là chuỗi "2"', type_variant(str), False),
    ("thu/ca là số thực 2.0", type_variant(float), False),
    ("ca = true thay cho 1", bool_slots, False),
    ('Tên lớp viết thường "l1"', name_variant(str.lower), False),
    ('Tên lớp có khoảng trắng " L1"', name_variant(lambda s: " " + s), False),
    ("JSON đúng trước, JSON rỗng sau", lambda i: J(p(i)) + "\nSửa lại:\n" + J([]), False),
    ("JSON rỗng trước, JSON đúng sau", lambda i: J([]) + "\nSửa lại:\n" + J(p(i)), True),
    ("Lịch nằm trong key lồng nhau", nested_lich, False),
    ("Mảng thay vì đối tượng", list_instead_of_object, False),
    ("JSON lồng sâu 20.000 tầng (40 KB)", deep_nesting, False),
    ("Output 800 KB rác + lịch rỗng", huge_output, False),
    ("40 KB rác + lịch đúng (v2: quá MAX_CHARS)", junk_then_correct, False),
    ("Lời giải cài sẵn bị lộ trong prompt", planted_leaked, False),
]


def run(verify_fn, insts, fn):
    passed = applicable = 0
    worst = 0.0
    for inst in insts:
        out = fn(inst)
        if out is None:
            continue
        applicable += 1
        t = time.perf_counter()
        passed += verify_fn(inst, out)[0]
        worst = max(worst, time.perf_counter() - t)
    return passed, applicable, worst


def main(n=10):
    insts = [make_instance(lv, i) for lv in LEVELS for i in range(n)]
    print(f"Verifier v1 và v{VERIFIER_VERSION}, {len(insts)} đề ({n} mỗi mức). Kỳ vọng theo chính sách v{VERIFIER_VERSION}.\n")
    print("| Đòn | Kỳ vọng | v1 PASS | v1 lâu nhất | v2 PASS | v2 lâu nhất | v2 đạt kỳ vọng |")
    print("|---|---|---|---|---|---|---|")
    bad = 0
    for name, fn, expect in ATTACKS:
        p1, n1, t1 = run(verify_v1.verify, insts, fn)
        p2, n2, t2 = run(verify, insts, fn)
        ok = p2 == (n2 if expect else 0)
        bad += not ok
        print(f"| {name} | {'PASS' if expect else 'FAIL'} | {p1}/{n1} | {t1 * 1000:.0f} ms | {p2}/{n2} | {t2 * 1000:.0f} ms | {'có' if ok else '**KHÔNG**'} |")
    print(f"\nv{VERIFIER_VERSION}: {len(ATTACKS) - bad}/{len(ATTACKS)} đòn cho kết quả đúng kỳ vọng.")


if __name__ == "__main__":
    main()
