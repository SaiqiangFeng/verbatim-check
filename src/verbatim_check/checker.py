"""Check each claim against the source files, verbatim.

Matching is deliberately dumb: collapse whitespace, then look for the
exact claim text. A paraphrase fails, a near-miss fails, a number that
differs by one digit fails. That is the point — the check must not do
the thinking for you.

One check per claim, so a single invented detail cannot carry the
whole conclusion.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .extract import Claim

_WS_RE = re.compile(r"\s+")


def _normalize(text: str) -> str:
    return _WS_RE.sub(" ", text).strip()


@dataclass(frozen=True)
class Source:
    path: str
    lines: list[str]

    @classmethod
    def load(cls, path: str | Path) -> "Source":
        p = Path(path)
        return cls(path=str(p), lines=p.read_text(encoding="utf-8").splitlines())


@dataclass(frozen=True)
class Result:
    claim: Claim
    passed: bool
    evidence: str | None  # "path:line" of the first verbatim match
    note: str | None = None  # computed detail, e.g. a ratio's arithmetic


def check_claims(claims: list[Claim], sources: list[Source]) -> list[Result]:
    # Normalized source text, plus a map from character offset back to
    # the line number, so evidence can cite a real location.
    indexed: list[tuple[Source, str, list[int]]] = []
    for source in sources:
        offsets: list[int] = []
        chunks: list[str] = []
        pos = 0
        for line in source.lines:
            norm = _normalize(line)
            chunks.append(norm)
            offsets.append(pos)
            pos += len(norm) + 1
        indexed.append((source, "\n".join(chunks), offsets))

    results: list[Result] = []
    for claim in claims:
        needle = _normalize(claim.text)
        evidence: str | None = None
        for source, haystack, offsets in indexed:
            at = haystack.find(needle)
            if at >= 0:
                line_no = _line_for_offset(offsets, at)
                evidence = f"{source.path}:{line_no}"
                break
        results.append(Result(claim=claim, passed=evidence is not None, evidence=evidence))
    return results


def _line_for_offset(offsets: list[int], at: int) -> int:
    line_no = 1
    for i, start in enumerate(offsets):
        if start <= at:
            line_no = i + 1
        else:
            break
    return line_no
