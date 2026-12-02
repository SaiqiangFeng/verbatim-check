"""Command-line entry point for verbatim-check."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .checker import Result, Source, check_claims
from .extract import extract_claims


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="verbatim-check",
        description="Check a draft against its sources, word for word.",
    )
    parser.add_argument("draft", help="draft file to check (Markdown or plain text)")
    parser.add_argument(
        "-s",
        "--source",
        action="append",
        required=True,
        metavar="PATH",
        help="a source file or directory (repeatable)",
    )
    parser.add_argument("--json", action="store_true", help="emit JSON instead of text")
    args = parser.parse_args(argv)

    try:
        draft_text = Path(args.draft).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"verbatim-check: cannot read draft: {exc}", file=sys.stderr)
        return 2

    sources: list[Source] = []
    for raw in args.source:
        path = Path(raw)
        try:
            if path.is_dir():
                files = sorted(p for p in path.rglob("*") if p.is_file())
            else:
                files = [path]
            for f in files:
                sources.append(Source.load(f))
        except OSError as exc:
            print(f"verbatim-check: cannot read source {raw}: {exc}", file=sys.stderr)
            return 2

    if not sources:
        print("verbatim-check: no source files found", file=sys.stderr)
        return 2

    claims = extract_claims(draft_text)
    results = check_claims(claims, sources)

    if args.json:
        print(json.dumps([_result_json(r) for r in results], ensure_ascii=False, indent=2))
    else:
        _print_text(results)

    failed = sum(1 for r in results if not r.passed)
    if not args.json:
        print()
        print(
            f"{len(results)} claims checked: "
            f"{len(results) - failed} passed, {failed} failed."
        )
    return 1 if failed else 0


def _result_json(result: Result) -> dict:
    return {
        "kind": result.claim.kind,
        "text": result.claim.text,
        "draft_line": result.claim.line,
        "passed": result.passed,
        "evidence": result.evidence,
    }


def _print_text(results: list[Result]) -> None:
    for r in results:
        status = "PASS" if r.passed else "FAIL"
        where = r.evidence if r.evidence else "not found in any source"
        print(f"{status}  {r.claim.text}  {where}")


if __name__ == "__main__":
    raise SystemExit(main())
