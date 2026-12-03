"""Chấm lại TOÀN BỘ log bằng verifier hiện tại, in số liệu theo từng model, xuất dataset.

Chạy:   python stats.py                       (đọc mọi file data/runs_*.jsonl)
        python stats.py --runs data/pilot_runs.jsonl --instances data/pilot_instances.jsonl --prefix pilot_
Đầu ra (trong data/, có tiền tố --prefix):
  kept.jsonl              lượt PASS, bỏ trùng (cùng model + cùng đề + cùng lịch chỉ giữ 1)
  rejected_samples.jsonl  mẫu bị loại: mỗi model, mỗi mã lỗi tối đa 3 mẫu, kèm toàn bộ mã
  stats.md                bảng số liệu (giống output in ra màn hình)
"""
import argparse
import glob
import json
from collections import Counter, defaultdict

from verify import CODES, VERIFIER_VERSION, extract_last_json, verify

LEVEL_ORDER = ["de", "vua", "kho"]


def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def canon(raw):
    obj = extract_last_json(raw)
    return tuple(sorted((e["lop"], e["thu"], e["ca"], e["phong"]) for e in obj["lich"]))


def cfg_of(r):
    gen = int(r["instance_id"][1]) if r["instance_id"].startswith("g") else 1
    return (r["model"], r.get("prompt_version", 1), r.get("format", "") or "tắt", r["temperature"], gen)


def section(cfg, runs, insts, kept, seen, rejected):
    out = []
    by_level = defaultdict(lambda: [0, 0])
    by_inst = defaultdict(list)
    code_count, first_code = Counter(), Counter()
    lat = []
    nkept = 0
    for r in runs:
        inst = insts[r["instance_id"]]
        ok, codes = verify(inst, r["raw_output"])
        lv = inst["level"]
        by_level[lv][0] += ok
        by_level[lv][1] += 1
        by_inst[r["instance_id"]].append(ok)
        code_count.update(codes)
        lat.append(r.get("latency_s", 0))
        if ok:
            key = (cfg, r["instance_id"], canon(r["raw_output"]))
            if key not in seen:
                seen.add(key)
                nkept += 1
                kept.append({
                    "instance_id": r["instance_id"], "level": lv, "model": r["model"],
                    "prompt": r["prompt"], "response": r["raw_output"],
                    "lich": extract_last_json(r["raw_output"])["lich"],
                })
        else:
            first_code[codes[0]] += 1
            for c in codes:
                bucket = rejected[(r["model"], c)]
                if len(bucket) < 3:
                    bucket.append({
                        "instance_id": r["instance_id"], "level": lv, "model": r["model"],
                        "codes": codes, "raw_output": r["raw_output"],
                    })
                    break

    total = len(runs)
    npass = sum(v[0] for v in by_level.values())
    out.append(f"## {cfg[0]}  (prompt v{cfg[1]}, chế độ JSON: {cfg[2]}, nhiệt độ {cfg[3]}, bộ sinh đề v{cfg[4]})\n")
    out.append(f"- Số đề: {len(by_inst)}, số lượt: {total}, trung bình {sum(lat) / max(total, 1):.1f} giây/lượt")
    out.append(f"- PASS: {npass}/{total} = {npass / total:.3f}")
    out.append(f"- Giữ lại sau khi bỏ trùng (cùng đề + cùng lịch): {nkept}\n")
    out.append("| Mức | PASS / lượt | Pass rate | Đề có cả PASS lẫn FAIL | Kỳ vọng 1 − pᵏ − (1 − p)ᵏ | Đề luôn PASS | Đề luôn FAIL |")
    out.append("|---|---|---|---|---|---|---|")
    for lv in LEVEL_ORDER:
        if lv not in by_level:
            continue
        p_, n_ = by_level[lv]
        groups = [v for i, v in by_inst.items() if insts[i]["level"] == lv]
        mixed = sum(1 for v in groups if any(v) and not all(v))
        allp = sum(1 for v in groups if all(v))
        allf = sum(1 for v in groups if not any(v))
        k = round(sum(len(v) for v in groups) / len(groups))
        p = p_ / n_
        exp = 1 - p ** k - (1 - p) ** k
        out.append(f"| {lv} | {p_}/{n_} | {p:.3f} | {mixed}/{len(groups)} | {exp:.3f} (k={k}) | {allp} | {allf} |")
    out.append("\n| Mã lỗi | Số lượt có mã này | Số lượt có mã này là mã đầu tiên |")
    out.append("|---|---|---|")
    for c in CODES:
        if code_count[c]:
            out.append(f"| {c} | {code_count[c]} | {first_code[c]} |")
    out.append(f"\nFAIL: {total - npass} lượt. Một lượt FAIL có thể có nhiều mã, nên cột giữa cộng lại lớn hơn.\n")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", default=None, help="mặc định: data/runs_*.jsonl")
    ap.add_argument("--instances", default="data/instances.jsonl")
    ap.add_argument("--prefix", default="", help="tiền tố tên file đầu ra, ví dụ pilot_")
    a = ap.parse_args()

    insts = {i["id"]: i for i in load(a.instances)}
    files = a.runs or sorted(glob.glob("data/runs_*.jsonl"))
    runs = [r for f in files for r in load(f)]
    unknown = {r["instance_id"] for r in runs} - set(insts)
    if unknown:
        raise SystemExit(f"Log có đề không nằm trong {a.instances}: {sorted(unknown)[:5]}")

    groups = defaultdict(list)
    for r in runs:
        groups[cfg_of(r)].append(r)

    kept, seen, rejected = [], set(), defaultdict(list)
    out = [f"# Số liệu (verifier v{VERIFIER_VERSION})\n", f"File log: {', '.join(files)}\n"]
    for cfg in sorted(groups):
        out += section(cfg, groups[cfg], insts, kept, seen, rejected)
    out.append(f"**Tổng dataset giữ lại: {len(kept)} mẫu.**")

    text = "\n".join(out)
    print(text)
    with open(f"data/{a.prefix}stats.md", "w", encoding="utf-8") as f:
        f.write(text + "\n")
    with open(f"data/{a.prefix}kept.jsonl", "w", encoding="utf-8") as f:
        for k in kept:
            f.write(json.dumps(k, ensure_ascii=False) + "\n")
    with open(f"data/{a.prefix}rejected_samples.jsonl", "w", encoding="utf-8") as f:
        for key in sorted(rejected):
            for x in rejected[key]:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
