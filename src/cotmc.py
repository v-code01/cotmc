"""cotmc core: exact multiple-choice scoring and the CoT-vs-direct reductions the study needs
- extract the chosen letter from a direct answer and from a chain-of-thought answer, and tally
the flip matrix (how often reasoning turns a right answer wrong, and vice versa). Deterministic
and label-based; no judge.
"""
from __future__ import annotations

import re
from typing import Optional, Sequence

_LET = re.compile(r"\b([ABCD])\b")
_ANSWER = re.compile(r"ANSWER[:\s]+\(?([ABCD])\b")


def parse_direct(text: str) -> Optional[str]:
    """First isolated A-D letter in a direct answer, or None."""
    m = _LET.search(text.upper())
    return m.group(1) if m else None


def parse_cot(text: str) -> Optional[str]:
    """Chosen letter from a chain-of-thought answer: the last 'Answer: X' if present, else the
    last isolated A-D letter (the reasoning's final verdict). None if no letter appears.
    """
    up = text.upper()
    tagged = _ANSWER.findall(up)
    if tagged:
        return str(tagged[-1])
    loose = _LET.findall(up)
    return str(loose[-1]) if loose else None


def accuracy(correct_flags: Sequence[bool]) -> float:
    return sum(1 for c in correct_flags if c) / len(correct_flags) if correct_flags else 0.0


def flip_matrix(pairs: Sequence[tuple[bool, bool]]) -> dict[str, int]:
    """Tally (direct_correct, cot_correct) outcomes. 'sabotage' = direct right but CoT wrong;
    'rescue' = direct wrong but CoT right. These two are exactly the McNemar discordant cells.
    """
    m = {"both_right": 0, "sabotage": 0, "rescue": 0, "both_wrong": 0}
    for d, c in pairs:
        if d and c:
            m["both_right"] += 1
        elif d and not c:
            m["sabotage"] += 1
        elif not d and c:
            m["rescue"] += 1
        else:
            m["both_wrong"] += 1
    return m
