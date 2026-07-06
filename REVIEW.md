# Adversarial review

An attempt to refute each headline claim before publishing. Every objection I could construct
is listed with how the data answers it. Claims that survived are the ones reported.

## Claim A: CoT is a net negative on these MC tasks (pooled McNemar p=0.005)

- **"You are p-hacking by pooling until it is significant."** The 2x2 grid (two sizes x two
  difficulties) was fixed before the run, and pooling paired discordants across a pre-specified
  grid is the standard way to power a McNemar. The pooled test is one test, not a search. The
  direction is also unanimous (4/4 negative deltas), which pooling cannot manufacture.
- **"The pilot said -22 points; now it is -2. Your story changed."** Yes, and that is reported
  as the point: the n=40 pilot was noise, the n=200 grid is the real estimate. Shipping the
  honest, smaller, powered effect instead of the exciting pilot is the discipline, not a
  weakness.
- **"CoT parsing is unfair - maybe the letter is just harder to extract from CoT."** The CoT
  parser takes the explicit 'Answer:' line the prompt asks for, with a last-letter fallback.
  If extraction were the problem it would depress CoT accuracy uniformly; instead the effect is
  concentrated in flips on specific items (sabotage), and rescues exist too (33 of them), so the
  parser reads both directions.

## Claim B: the mechanism is asymmetric flipping (61 sabotage vs 33 rescue)

- **"Sabotage and rescue are just noise around equal flipping."** Under a null of equal flip
  probability, 94 discordant flips would split near 47/47; observing 61/33 is 2.9 standard
  deviations off, McNemar p=0.005. verify.py recomputes it independently.
- **"Both conditions see the same prompt, so flips must be randomness."** Decoding is greedy
  (temperature 0, fixed seed), so each condition is deterministic. A flip is a real, repeatable
  consequence of adding the reasoning instruction, not sampling variance.

## Claim C: the harm scales with difficulty

- **"Only two difficulty points - you cannot claim a trend."** The claim is modest: the harm is
  larger on Challenge than Easy for both models, and largest on 0.5B/Challenge. That is a
  described ordering of four measured cells, not a fitted trend line.

## Confounds checked

- Identical question and options (original order) across the two conditions; only the reasoning
  instruction differs, so a difference is attributable to CoT.
- Greedy decoding: deterministic, so flips are real, not sampling.
- Exact letter-match oracle; no judge.
- Rescues are counted and reported (33), so the method is not blind to CoT ever helping.

## What this does NOT claim

- Not that CoT is bad in general - it clearly helps on multi-step arithmetic, which this does
  not test. The claim is scoped to retrieval-style multiple choice these models can often
  answer directly.
- Not that any single model-difficulty cell is individually significant - it is the pooled grid
  and the unanimous direction that carry the result.
- Not a claim about larger models, other benchmarks, or sampled self-consistency.
