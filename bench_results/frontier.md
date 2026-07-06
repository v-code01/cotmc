# cotmc: chain-of-thought vs direct answering on multiple choice

Each item is asked twice with identical options in original order: once for a
direct letter, once forcing step-by-step reasoning before the letter. Greedy
decoding. Two difficulties (ARC-Easy, ARC-Challenge) x two model sizes. The flip
matrix counts where reasoning turns a correct answer wrong (sabotage) or a wrong
answer right (rescue); those are the McNemar discordant cells.

## 1.5B / easy (n=200)

- direct accuracy: 0.905
- chain-of-thought accuracy: 0.885 (delta -0.020)
- McNemar direct vs CoT: p=0.3877
- flip matrix: both-right 173, sabotage (right->wrong) 8, rescue (wrong->right) 4, both-wrong 15

## 1.5B / challenge (n=200)

- direct accuracy: 0.725
- chain-of-thought accuracy: 0.680 (delta -0.045)
- McNemar direct vs CoT: p=0.1221
- flip matrix: both-right 127, sabotage (right->wrong) 18, rescue (wrong->right) 9, both-wrong 46

## 0.5B / easy (n=200)

- direct accuracy: 0.690
- chain-of-thought accuracy: 0.670 (delta -0.020)
- McNemar direct vs CoT: p=0.5413
- flip matrix: both-right 124, sabotage (right->wrong) 14, rescue (wrong->right) 10, both-wrong 52

## 0.5B / challenge (n=200)

- direct accuracy: 0.460
- chain-of-thought accuracy: 0.405 (delta -0.055)
- McNemar direct vs CoT: p=0.0708
- flip matrix: both-right 71, sabotage (right->wrong) 21, rescue (wrong->right) 10, both-wrong 98

## Pooled across the 2x2 grid (800 paired items)

- CoT never helps: negative delta in 4/4 cells
- sabotage exceeds rescue in 4/4 cells
- pooled flips: sabotage 61 vs rescue 33
- pooled McNemar (sabotage vs rescue): p=0.0051

