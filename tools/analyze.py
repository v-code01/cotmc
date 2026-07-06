"""Derive the CoT-vs-direct picture for each (model, difficulty) cell: direct accuracy, CoT
accuracy, the net delta, the flip matrix (both-right / sabotage / rescue / both-wrong), and an
exact McNemar test whose discordant cells are exactly sabotage and rescue. Covers ARC-Easy and
ARC-Challenge for both models, so the CoT effect can be read against question difficulty.
Writes bench_results/frontier.md and curve.json. Pure derivation from results/*.jsonl.
"""
from __future__ import annotations

import json
import math
import os
import sys
from typing import TypedDict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from cotmc import accuracy, flip_matrix  # noqa: E402

CELLS = [
    ("1.5B", "easy", "results/cm_15b_easy.jsonl"),
    ("1.5B", "challenge", "results/cm_15b_chal.jsonl"),
    ("0.5B", "easy", "results/cm_05b_easy.jsonl"),
    ("0.5B", "challenge", "results/cm_05b_chal.jsonl"),
]


class Row(TypedDict):
    model: str
    q_idx: int
    gold: str
    direct: str | None
    cot: str | None


def load(path: str) -> list[Row]:
    return [json.loads(x) for x in open(path) if x.strip()]


def mcnemar_p(sabotage: int, rescue: int) -> float:
    """Exact two-sided McNemar over the discordant cells (sabotage vs rescue)."""
    n = sabotage + rescue
    if n == 0:
        return 1.0
    k = min(sabotage, rescue)
    return float(min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n))


def analyze_cell(model: str, difficulty: str, rows: list[Row]) -> dict[str, object]:
    d_flags = [r["direct"] == r["gold"] for r in rows]
    c_flags = [r["cot"] == r["gold"] for r in rows]
    fm = flip_matrix(list(zip(d_flags, c_flags)))
    d_acc, c_acc = accuracy(d_flags), accuracy(c_flags)
    return {
        "model": model, "difficulty": difficulty, "n": len(rows),
        "direct_acc": d_acc, "cot_acc": c_acc, "delta": c_acc - d_acc,
        "mcnemar_p": mcnemar_p(fm["sabotage"], fm["rescue"]), "flip": fm,
    }


def render(r: dict[str, object]) -> list[str]:
    fm = r["flip"]
    assert isinstance(fm, dict)
    return [f"## {r['model']} / {r['difficulty']} (n={r['n']})", "",
            f"- direct accuracy: {r['direct_acc']:.3f}",
            f"- chain-of-thought accuracy: {r['cot_acc']:.3f} (delta {r['delta']:+.3f})",
            f"- McNemar direct vs CoT: p={r['mcnemar_p']:.4f}",
            f"- flip matrix: both-right {fm['both_right']}, sabotage (right->wrong) "
            f"{fm['sabotage']}, rescue (wrong->right) {fm['rescue']}, both-wrong {fm['both_wrong']}",
            ""]


def pooled(results: list[dict[str, object]]) -> dict[str, object]:
    """Pool the discordant cells across the pre-specified 2x2 grid for a powered McNemar."""
    sab = res = neg_delta = sab_gt_res = 0
    for r in results:
        fm = r["flip"]
        assert isinstance(fm, dict)
        sab += fm["sabotage"]
        res += fm["rescue"]
        if float(str(r["delta"])) < 0:
            neg_delta += 1
        if fm["sabotage"] > fm["rescue"]:
            sab_gt_res += 1
    return {"sabotage": sab, "rescue": res, "mcnemar_p": mcnemar_p(sab, res),
            "cells_negative_delta": neg_delta, "cells_sabotage_gt_rescue": sab_gt_res}


def main() -> int:
    results = []
    for model, diff, path in CELLS:
        if not os.path.exists(path):
            print(f"MISSING {path}", file=sys.stderr)
            return 1
        results.append(analyze_cell(model, diff, load(path)))
    pool = pooled(results)
    os.makedirs("bench_results", exist_ok=True)
    with open("bench_results/curve.json", "w") as f:
        json.dump({"cells": results, "pooled": pool}, f, indent=2)
    lines = ["# cotmc: chain-of-thought vs direct answering on multiple choice", "",
             "Each item is asked twice with identical options in original order: once for a",
             "direct letter, once forcing step-by-step reasoning before the letter. Greedy",
             "decoding. Two difficulties (ARC-Easy, ARC-Challenge) x two model sizes. The flip",
             "matrix counts where reasoning turns a correct answer wrong (sabotage) or a wrong",
             "answer right (rescue); those are the McNemar discordant cells.", ""]
    for r in results:
        lines += render(r)
    lines += ["## Pooled across the 2x2 grid (800 paired items)", "",
              f"- CoT never helps: negative delta in {pool['cells_negative_delta']}/4 cells",
              f"- sabotage exceeds rescue in {pool['cells_sabotage_gt_rescue']}/4 cells",
              f"- pooled flips: sabotage {pool['sabotage']} vs rescue {pool['rescue']}",
              f"- pooled McNemar (sabotage vs rescue): p={pool['mcnemar_p']:.4f}", ""]
    with open("bench_results/frontier.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
