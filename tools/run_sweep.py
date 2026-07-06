"""For each ARC-Easy item, ask the model twice with the SAME options in their original order:
once for a direct letter answer, once forcing chain-of-thought before the letter. Record the
chosen letter under each condition. Greedy decoding, exact letter extraction, no judge. The
only thing that varies between the two records is the reasoning instruction, so the difference
isolates the effect of CoT. Writes results/<model>.jsonl, one row per item.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from cotmc import parse_cot, parse_direct  # noqa: E402

_DIRECT = ("Answer the multiple-choice question with only the letter "
           "(A, B, C, or D) of the correct option.")
_COT = ("Think step by step, then on a new line write 'Answer: X' where X is the "
        "letter (A, B, C, or D) of the correct option.")
_LETTERS = "ABCD"


def gen(url: str, model: str, question: str, opts: list[str], sysmsg: str, mx: int) -> str:
    body = "\n".join([question] + [f"{_LETTERS[i]}. {opts[i]}" for i in range(4)])
    payload = json.dumps({"model": model,
                          "messages": [{"role": "system", "content": sysmsg},
                                       {"role": "user", "content": body}],
                          "temperature": 0.0, "max_tokens": mx, "seed": 1}).encode()
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            j = json.loads(r.read())
        return str(j["choices"][0]["message"]["content"])
    except Exception:  # noqa: BLE001
        return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="8081")
    ap.add_argument("--model", default="qwen-cm")
    ap.add_argument("--data", default="data/arc_mc.json")
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    url = f"http://127.0.0.1:{args.port}/v1/chat/completions"
    items = json.load(open(args.data))[: args.n]
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", buffering=1) as out:
        for qi, it in enumerate(items):
            opts = it["options"]
            direct = parse_direct(gen(url, args.model, it["question"], opts, _DIRECT, 8))
            cot = parse_cot(gen(url, args.model, it["question"], opts, _COT, 256))
            out.write(json.dumps({"model": args.model, "q_idx": qi, "gold": it["answer"],
                                  "direct": direct, "cot": cot}) + "\n")
            if (qi + 1) % 25 == 0:
                print(f"  {args.model} {qi + 1}/{len(items)}", flush=True)
    print(f"# SWEEP_DONE {args.model}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
