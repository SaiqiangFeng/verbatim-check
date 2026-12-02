"""Recompute ratio claims instead of trusting them.

A draft often states a proportion in words — "255 美元是 1000 美元的
四分之一" — while the raw numbers are checked verbatim elsewhere. This
module checks the arithmetic itself: it finds a fraction or percent
expression, takes the two numbers nearest before it on the same line,
and verifies part / whole against the claimed ratio within a 5%
relative tolerance.

It is a heuristic, not a proof. It assumes the two nearest preceding
numbers are the part and the whole, and it only reads Chinese word
order (both numbers before the fraction). English word order ("a
quarter of 1000") and "more / less by X%" comparisons are not checked.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .extract import Claim, _NUMBER_RE

# Chinese fraction words and their values. "百分之" and "%" take a
# number from the expression itself.
_FRACTION_WORDS = {
    "一半": 0.5,
    "三分之一": 1 / 3,
    "四分之一": 0.25,
    "五分之一": 0.2,
    "十分之一": 0.1,
    "一倍": 1.0,
    "两倍": 2.0,
    "三倍": 3.0,
}

_FRACTION_RE = re.compile(
    r"(一半|三分之一|四分之一|五分之一|十分之一|一倍|两倍|三倍|百分之\d+(?:\.\d+)?|\d+(?:\.\d+)?%)"
)

#: A claim passes when the computed ratio is within this relative
#: distance of the claimed one (255/1000 = 25.5% against a claimed
#: quarter is 2% off, so it passes; against a claimed half it fails).
TOLERANCE = 0.05


@dataclass(frozen=True)
class Comparison:
    part: float
    whole: float
    claimed: float
    text: str  # the draft line the comparison was read from, trimmed
    line: int


def extract_comparisons(draft: str) -> list[Comparison]:
    found: list[Comparison] = []
    seen: set[tuple[str, float, float, float]] = set()
    for lineno, line in enumerate(draft.splitlines(), start=1):
        for match in _FRACTION_RE.finditer(line):
            claimed = _claimed_value(match.group(1))
            if claimed is None:
                continue
            # Only numbers written before the expression count, so a
            # percent sign's own digits are never mistaken for a value.
            numbers = [
                n
                for m in _NUMBER_RE.finditer(line[: match.start()])
                if (n := _parse_number(m.group(0))) is not None
            ]
            if len(numbers) < 2:
                continue
            part, whole = numbers[-2], numbers[-1]
            if whole == 0:
                continue
            key = (line.strip(), part, whole, claimed)
            if key in seen:
                continue
            seen.add(key)
            found.append(
                Comparison(part=part, whole=whole, claimed=claimed, text=line.strip(), line=lineno)
            )
    return found


def check_comparison(comp: Comparison) -> tuple[bool, float]:
    """Return (passed, actual ratio) for one comparison."""
    actual = comp.part / comp.whole
    return abs(actual - comp.claimed) <= TOLERANCE * comp.claimed, actual


def comparison_claim(comp: Comparison) -> Claim:
    return Claim(kind="ratio", text=comp.text, line=comp.line)


def _claimed_value(expr: str) -> float | None:
    if expr in _FRACTION_WORDS:
        return _FRACTION_WORDS[expr]
    if expr.startswith("百分之"):
        try:
            return float(expr[3:]) / 100
        except ValueError:
            return None
    if expr.endswith("%"):
        try:
            return float(expr[:-1]) / 100
        except ValueError:
            return None
    return None


def _parse_number(text: str) -> float | None:
    cleaned = text.replace(",", "").strip("$¥€£%")
    try:
        return float(cleaned)
    except ValueError:
        return None
