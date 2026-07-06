#!/usr/bin/env bash
# Regenerate the direct-vs-CoT sweep on ARC-Easy and ARC-Challenge for both models.
# Usage: ./reproduce.sh PORT_15B PORT_05B
set -euo pipefail
cd "$(dirname "$0")"
P15="${1:-8081}"; P05="${2:-8082}"
. .venv/bin/activate
base="https://huggingface.co/datasets/allenai/ai2_arc/resolve/main"
if [ ! -f data/arc_mc.json ]; then mkdir -p data
  curl -sL "$base/ARC-Easy/test-00000-of-00001.parquet" -o data/arc_easy_test.parquet
  python tools/prep_data.py data/arc_easy_test.parquet data/arc_mc.json; fi
if [ ! -f data/arc_challenge.json ]; then
  curl -sL "$base/ARC-Challenge/test-00000-of-00001.parquet" -o data/arc_challenge_test.parquet
  python tools/prep_data.py data/arc_challenge_test.parquet data/arc_challenge.json; fi
python tools/run_sweep.py --port "$P15" --model qwen-cm   --data data/arc_mc.json        --n 200 --out results/cm_15b_easy.jsonl
python tools/run_sweep.py --port "$P15" --model qwen-cm   --data data/arc_challenge.json  --n 200 --out results/cm_15b_chal.jsonl
python tools/run_sweep.py --port "$P05" --model qwen-cm05 --data data/arc_mc.json        --n 200 --out results/cm_05b_easy.jsonl
python tools/run_sweep.py --port "$P05" --model qwen-cm05 --data data/arc_challenge.json  --n 200 --out results/cm_05b_chal.jsonl
python tools/analyze.py
python tools/verify.py
echo "regenerated results; see bench_results/frontier.md"
