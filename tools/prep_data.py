"""Convert an ARC test parquet (Easy or Challenge) into a compact JSON of clean 4-choice
items in original A/B/C/D option order (question, options, gold letter). One-time data prep.
"""
from __future__ import annotations

import json
import os
import sys

import pyarrow.parquet as pq


def main() -> int:
    src = sys.argv[1] if len(sys.argv) > 1 else "data/arc_easy_test.parquet"
    dst = sys.argv[2] if len(sys.argv) > 2 else "data/arc_mc.json"
    if not os.path.exists(src):
        print(f"MISSING {src}", file=sys.stderr)
        return 1
    rows = pq.read_table(src).to_pylist()  # type: ignore[no-untyped-call]
    out = []
    for r in rows:
        ch = r["choices"]
        labels = list(ch["label"])
        texts = list(ch["text"])
        if len(labels) == 4 and labels == ["A", "B", "C", "D"] and r["answerKey"] in labels:
            out.append({"id": r["id"], "question": r["question"],
                        "options": texts, "answer": r["answerKey"]})
    with open(dst, "w") as f:
        json.dump(out, f)
    print(f"wrote {len(out)} clean 4-choice items to {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
