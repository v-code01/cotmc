#!/usr/bin/env python3
"""Independent verification of the headline, sharing NO code with src/cotmc.py or
tools/analyze.py. Re-reads the four raw JSONL cells and recomputes, from scratch, the
direct/CoT accuracy, the sabotage and rescue counts, and the pooled McNemar across the 2x2
grid, then asserts the headline: (1) CoT never improves accuracy - the delta is negative in
all four cells; (2) sabotage exceeds rescue in all four cells; (3) pooled across the 800
paired items, CoT causes significantly more sabotage than rescue (exact McNemar p<0.05).
Exit non-zero on mismatch. Run in the ship gate.
"""
from __future__ import annotations

import json
import sys
from math import comb

CELLS = [
    ("1.5B", "easy", "results/cm_15b_easy.jsonl"),
    ("1.5B", "challenge", "results/cm_15b_chal.jsonl"),
    ("0.5B", "easy", "results/cm_05b_easy.jsonl"),
    ("0.5B", "challenge", "results/cm_05b_chal.jsonl"),
]


def cell_counts(path: str) -> tuple[float, float, int, int]:
    n = sab = res = d_hits = c_hits = 0
    for line in open(path):
        if not line.strip():
            continue
        r = json.loads(line)
        d = r["direct"] == r["gold"]
        c = r["cot"] == r["gold"]
        n += 1
        d_hits += 1 if d else 0
        c_hits += 1 if c else 0
        if d and not c:
            sab += 1
        elif c and not d:
            res += 1
    return d_hits / n, c_hits / n, sab, res


def mcnemar(sab: int, res: int) -> float:
    tot = sab + res
    if tot == 0:
        return 1.0
    k = min(sab, res)
    return float(min(1.0, 2 * sum(comb(tot, i) for i in range(k + 1)) / 2 ** tot))


def main() -> int:
    tot_sab = tot_res = 0
    all_neg = all_sab_gt = True
    for model, diff, path in CELLS:
        d_acc, c_acc, sab, res = cell_counts(path)
        tot_sab += sab
        tot_res += res
        if not (c_acc - d_acc) < 0:
            all_neg = False
        if not sab > res:
            all_sab_gt = False
        print(f"  {model}/{diff}: direct {d_acc:.3f}, CoT {c_acc:.3f} "
              f"({c_acc - d_acc:+.3f}), sabotage {sab} vs rescue {res}")
    p = mcnemar(tot_sab, tot_res)
    print(f"  pooled: sabotage {tot_sab} vs rescue {tot_res}, McNemar p={p:.4f}")
    print(f"  CoT never helps (all 4 deltas < 0): {all_neg}")
    print(f"  sabotage > rescue in all 4 cells: {all_sab_gt}")

    if all_neg and all_sab_gt and p < 0.05:
        print("VERIFY OK: CoT never helps on these MC tasks, sabotage exceeds rescue "
              "everywhere, and the pooled effect is significant")
        return 0
    print("VERIFY FAILED", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
