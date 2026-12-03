"""Gọi model qua Ollama, k lượt mỗi đề, ghi output THÔ vào JSONL (không chấm ở đây).

Chấm điểm do stats.py làm lại từ log, nên sửa verifier không cần chạy model lại.
Chạy lại lệnh sẽ bỏ qua các lượt đã có trong log (resume được).

Ví dụ: python run.py --n 10 --k 6 --model qwen2.5:1.5b
"""
import argparse
import json
import os
import time

import requests

from gen import make_instance
from prompt import PROMPT_VERSION, build_prompt

OLLAMA = os.environ.get("OLLAMA_HOST", "http://localhost:11434")


def call(model, prompt, temperature, seed, num_predict, fmt, num_gpu=None):
    body = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperature, "seed": seed, "num_predict": num_predict, "num_ctx": 4096},
    }
    if num_gpu is not None:
        body["options"]["num_gpu"] = num_gpu  # số layer lên GPU; 3B trên GTX 1050 Ti phải < 36
    if fmt:
        body["format"] = fmt  # Ollama ép output thành JSON hợp lệ
    r = requests.post(f"{OLLAMA}/api/generate", json=body, timeout=600)
    r.raise_for_status()
    j = r.json()
    return j["response"], j.get("eval_count")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen2.5:1.5b")
    ap.add_argument("--levels", default="de,vua,kho")
    ap.add_argument("--start", type=int, default=0, help="chỉ số đề đầu tiên mỗi mức")
    ap.add_argument("--n", type=int, default=10, help="số đề mỗi mức")
    ap.add_argument("--k", type=int, default=6, help="số lượt mỗi đề")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--num-predict", type=int, default=800)
    ap.add_argument("--format", default="", help='"json" để bật chế độ JSON của Ollama; mặc định tắt')
    ap.add_argument("--num-gpu", type=int, default=None, help="số layer đưa lên GPU (ảnh hưởng tốc độ, không đổi kết quả)")
    ap.add_argument("--instances", default="data/instances.jsonl")
    ap.add_argument("--out", default="data/runs.jsonl")
    a = ap.parse_args()

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    done = set()
    if os.path.exists(a.out):
        with open(a.out, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                done.add((r["instance_id"], r["model"], r["temperature"], r.get("prompt_version", 1), r.get("format", ""), r["run_idx"]))
    known = set()
    if os.path.exists(a.instances):
        with open(a.instances, encoding="utf-8") as f:
            known = {json.loads(l)["id"] for l in f}

    insts = [make_instance(lv, i) for lv in a.levels.split(",") for i in range(a.start, a.start + a.n)]
    with open(a.instances, "a", encoding="utf-8") as f:
        for inst in insts:
            if inst["id"] not in known:
                f.write(json.dumps(inst, ensure_ascii=False) + "\n")

    todo = [(inst, k) for k in range(a.k) for inst in insts
            if (inst["id"], a.model, a.temperature, PROMPT_VERSION, a.format, k) not in done]
    print(f"{len(todo)} lượt cần chạy ({len(insts)} đề x {a.k} lượt, đã có {len(insts) * a.k - len(todo)})", flush=True)
    t_all = time.time()
    with open(a.out, "a", encoding="utf-8") as f:
        for n, (inst, k) in enumerate(todo, 1):
            prompt = build_prompt(inst)
            seed = inst["seed"] * 100 + k
            t0 = time.time()
            raw, ntok = call(a.model, prompt, a.temperature, seed, a.num_predict, a.format, a.num_gpu)
            rec = {
                "instance_id": inst["id"], "level": inst["level"], "model": a.model,
                "temperature": a.temperature, "prompt_version": PROMPT_VERSION, "format": a.format,
                "run_idx": k, "seed": seed,
                "prompt": prompt, "raw_output": raw, "eval_tokens": ntok,
                "latency_s": round(time.time() - t0, 2),
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            if n % 10 == 0 or n == len(todo):
                el = time.time() - t_all
                print(f"{n}/{len(todo)}  {el / n:.1f}s/lượt  còn ~{el / n * (len(todo) - n) / 60:.1f} phút", flush=True)


if __name__ == "__main__":
    main()
