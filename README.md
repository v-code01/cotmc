# cotmc

Does forcing **chain-of-thought** help on multiple-choice questions, or does the reasoning get
in the way? This asks two instruction-tuned models (Qwen2.5 1.5B and 0.5B) every ARC question
twice - once for a direct letter, once with step-by-step reasoning before the letter - across
two difficulty levels (ARC-Easy and ARC-Challenge), with an exact letter-match oracle and no
judge.

The headline: **on these multiple-choice tasks, chain-of-thought is a net negative.** It never
improves accuracy in any of the four model-by-difficulty cells, and pooled across 800 paired
questions it turns nearly twice as many correct answers wrong as it rescues (61 sabotage vs 33
rescue, exact McNemar p=0.005). The harm grows with question difficulty.

## Method

- Each item is asked twice with identical options in their original order: a **direct**
  condition ("answer with only the letter") and a **CoT** condition ("think step by step, then
  write 'Answer: X'"). The only thing that changes is the reasoning instruction.
- Greedy decoding (temperature 0). Direct answers extract the first A-D letter; CoT answers
  take the letter on the "Answer:" line (falling back to the reasoning's last letter).
- The **flip matrix** counts, per item, whether reasoning changed the outcome: **sabotage** =
  direct right but CoT wrong; **rescue** = direct wrong but CoT right. These are exactly the
  discordant cells of a paired McNemar test.
- Two difficulties (ARC-Easy, ARC-Challenge) and two model sizes, n=200 items each - a 2x2 grid
  of 800 paired questions.

## Pre-registered prediction

Written down before the full run (a small pilot probe on 40 easy items showed a dramatic
CoT collapse of 10-22 points):

> CoT will hurt accuracy on multiple choice because it opens the door to reasoning a correct
> answer into a wrong one, and it will hurt the small model more.

How it held up, reported honestly:

- **The direction held and is significant when powered.** CoT never helped (negative in 4/4
  cells), sabotage exceeded rescue in 4/4 cells, and the pooled McNemar over 800 items is
  p=0.005.
- **The pilot's magnitude was noise.** At n=200 per cell the effect is a modest 2-5 points and
  no single cell reaches p<0.05 on its own. The scary 22-point pilot collapse did not survive
  powering - which is exactly why the study was run at n=200 across a pre-specified grid and
  tested by pooling, rather than shipped off the probe.
- **Difficulty matters more than size.** The harm is larger on ARC-Challenge (both models) than
  on ARC-Easy; the worst cell is the small model on hard questions.

## Results

| model / difficulty | direct | CoT | delta | McNemar p | sabotage : rescue |
|--------------------|-------:|----:|------:|----------:|-------------------|
| 1.5B / easy        | 0.905  | 0.885 | -0.020 | 0.388 | 8 : 4   |
| 1.5B / challenge   | 0.725  | 0.680 | -0.045 | 0.122 | 18 : 9  |
| 0.5B / easy        | 0.690  | 0.670 | -0.020 | 0.541 | 14 : 10 |
| 0.5B / challenge   | 0.460  | 0.405 | -0.055 | 0.071 | 21 : 10 |
| **pooled (800)**   |        |       |        | **0.005** | **61 : 33** |

Full numbers in `bench_results/frontier.md`.

## What this shows

1. **CoT does not help these models on multiple choice - it hurts.** Every cell has a negative
   delta; the pooled effect is significant (p=0.005). Reasoning before a letter answer is a net
   loss here.
2. **The mechanism is asymmetric flipping.** Across 800 items, reasoning flipped 61 correct
   answers to wrong and only 33 wrong to right. When the model can often answer directly,
   thinking out loud mostly manufactures ways to change a right answer.
3. **The harm scales with difficulty.** The negative delta and the sabotage-to-rescue imbalance
   are larger on ARC-Challenge than ARC-Easy, and largest for the small model on hard questions
   (0.5B/challenge, -0.055, 21:10).
4. **Per-cell tests were underpowered; the grid was not.** No individual n=200 cell reaches
   significance, but the unanimous direction (4/4 negative, 4/4 sabotage-heavy) and the pooled
   McNemar make the effect clear. This is why the pilot's single-cell signal needed the grid.

## Limitations and falsifiers

- Two model sizes, one benchmark family (ARC), one prompt pair, greedy decoding. Not a claim
  about larger models, other tasks (CoT clearly helps on multi-step arithmetic), or sampled
  self-consistency.
- The effect is real but modest per cell; the strength of the claim rests on the pooled test
  and the unanimous direction, both reported.
- **Falsifier:** if any cell had shown CoT significantly *helping*, the "net negative" claim
  would be in doubt. None did; all four lean negative.
- **Falsifier:** if pooled sabotage did not significantly exceed rescue, the headline dies. It
  does (61 vs 33, p=0.005).
- The adversarial pass that tried to refute each claim is in `REVIEW.md`.

## Reproduce

```bash
./scripts/gate.sh                 # ruff + mypy --strict + pytest + ASCII + independent verify
./reproduce.sh 8081 8082          # rerun both models on both difficulties
```

`tools/verify.py` recomputes the per-cell accuracies, the flip counts, and the pooled McNemar
straight from the raw JSONL, sharing no code with the analysis, and the ship gate runs it.

## Layout

```
src/cotmc.py         exact MC scoring + direct/CoT letter extraction + flip matrix
tests/test_cotmc.py  5 unit tests, including the CoT answer parser and the flip matrix
tools/prep_data.py   ARC parquet -> clean 4-choice JSON (original option order)
tools/run_sweep.py   paired direct-vs-CoT sweep per item
tools/analyze.py     per-cell accuracy, flip matrix, McNemar, and the pooled grid test
tools/verify.py      independent recompute of the headline claims (in the gate)
bench_results/       frontier.md + curve.json
claims.toml          every claim tied to its evidence
REVIEW.md            adversarial refutation attempt
```

MIT licensed.
