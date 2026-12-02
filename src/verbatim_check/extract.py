"""Extract checkable claims from a draft.

Two kinds of claim, and nothing else, because only these two can be
verified word for word without interpretation:

- quoted phrases: text inside paired quotation marks;
- numbers: integers, decimals, thousands-separated figures, percentages.

A claim carries the line it came from, so a failure points back at the
draft instead of at an abstraction.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Paired quote marks, Chinese and Western. The closing mark must match
# the opening one; mixed pairs do not count as a quote.
_QUOTE_PAIRS = [
    ("\u201c", "\u201d"),  # “ ”
    ('"', '"'),
    ("\u300c", "\u300d"),  # 「 」
    ("\u300e", "\u300f"),  # 『 』
    ("\u2018", "\u2019"),  # ‘ ’
]

# A number: optional sign and currency, digits with optional thousands
# separators and decimals, optional percent sign. A digit run glued to
# ASCII letters (S3E6, E1) is an identifier, not a claim.
_NUMBER_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:[$¥€£]?\d{1,3}(?:,\d{3})+(?:\.\d+)?%?|\d+(?:\.\d+)?%?)(?![A-Za-z0-9])"
)

# Line or column references (12:34, line 42, p. 7) are not claims.
_NOISE_RE = re.compile(r"^\d{1,2}:\d{2}$")

MIN_QUOTE_LEN = 4


@dataclass(frozen=True)
class Claim:
    kind: str  # "quote" or "number"
    text: str
    line: int


def extract_claims(draft: str) -> list[Claim]:
    claims: list[Claim] = []
    seen: set[tuple[str, str]] = set()
    for lineno, line in enumerate(draft.splitlines(), start=1):
        for kind, text in _claims_in_line(line):
            key = (kind, text)
            if key in seen:
                continue
            seen.add(key)
            claims.append(Claim(kind=kind, text=text, line=lineno))
    return claims


def _claims_in_line(line: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for text in _quoted_spans(line):
        found.append(("quote", text))
    for match in _NUMBER_RE.finditer(line):
        text = match.group(0)
        if _NOISE_RE.match(text):
            continue
        found.append(("number", text))
    return found


def _quoted_spans(line: str) -> list[str]:
    spans: list[str] = []
    for open_mark, close_mark in _QUOTE_PAIRS:
        start = 0
        while True:
            i = line.find(open_mark, start)
            if i < 0:
                break
            j = line.find(close_mark, i + 1)
            if j < 0:
                break
            inner = line[i + 1 : j].strip()
            if len(inner) >= MIN_QUOTE_LEN:
                spans.append(inner)
            start = j + 1
    return spans
