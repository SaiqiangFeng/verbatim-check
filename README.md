# verbatim-check

Check a draft against its sources, word for word.

A draft is only as good as its originals. `verbatim-check` takes a draft
(Markdown or plain text) and one or more source files, pulls out the
checkable claims — quoted phrases and numbers — and verifies each one
appears verbatim in the sources. Anything it cannot find is reported as
a failure with the exact claim, so nothing invented slips through.

This is the command-line form of a working method: never evaluate from a
summary, check every number against the original, and split a long
evaluation into one check per claim.

## Install

Requires Python 3.9+ and nothing else (standard library only).

```sh
pip install verbatim-check
# or run it straight from a checkout:
python -m verbatim_check --help
```

## Usage

```sh
verbatim-check draft.md --source sources/review-1.md --source sources/review-2.md
verbatim-check draft.md -s sources/ -s notes.md --json
```

Example output:

```
PASS  西泠五物  examples/source.md:4
PASS  96,125    examples/source.md:3
FAIL  64        not found in any source
FAIL  255       not found in any source

4 claims checked: 2 passed, 2 failed.
```

Try it yourself: `python -m verbatim_check examples/draft.md -s examples/source.md`

Exit code is `0` when every claim passes, `1` otherwise.

## What it checks (v0.2)

- **Quoted phrases** — text inside `"..."`, `"..."`, `"..."`, `"..."`,
  `「...」`, `『...』`, `‘...’`, and `“...”`. Minimum 4 characters.
- **Numbers** — integers, decimals, thousands-separated figures and
  percentages, e.g. `255`, `96,125`, `3.5%`, `$1,000`.

Matching is verbatim after collapsing whitespace; a number must match
exactly as written, so `255` does not pass because a source says `254`.
- **Ratios** — a fraction or percent stated in words (`四分之一`,
  `25%`, `两倍`) is recomputed from the two nearest preceding numbers
  on the same line, within a 5% relative tolerance. `255/1000 = 25.5%`
  passes as a quarter and fails as a half. This catches exactly the
  kind of error that slipped into an early draft once: "不到四分之一"
  for a value that was in fact just over a quarter.

## What it does not check (yet)

- Paraphrases — by design. If a claim is not worded exactly as the
  source, it fails, and the draft should quote the source or drop it.
- Ratios in English word order ("a quarter of 1000") and "more / less
  by X%" comparisons — the ratio check only reads Chinese word order,
  with both numbers before the fraction.
- Images, audio and video — collect those originals separately and
  cite them by file or link.

## Why

This tool grew out of a real review workflow, where a second model's
summary introduced invented season names, wrong dates and fabricated
details into a 54-episode writing project. The only fix that worked was
going back to the verbatim originals and checking every claim against
them, one at a time.

## License

MIT.
