"""Tests for verbatim-check. Run: python -m unittest discover -s tests -v"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from verbatim_check.checker import Source, check_claims  # noqa: E402
from verbatim_check.extract import extract_claims  # noqa: E402


def _check(draft: str, sources: list[str]) -> list:
    srcs = [Source(path=f"s{i}.md", lines=s.splitlines()) for i, s in enumerate(sources)]
    return check_claims(extract_claims(draft), srcs)


class TestExtract(unittest.TestCase):
    def test_quote_and_number_extracted(self):
        claims = extract_claims('他说“彻底抽空”，一共 255 美元。')
        self.assertEqual({(c.kind, c.text) for c in claims}, {("quote", "彻底抽空"), ("number", "255")})

    def test_short_quote_ignored(self):
        self.assertEqual(extract_claims('他说“好”。'), [])

    def test_duplicate_claim_checked_once(self):
        claims = extract_claims("255 美元，255 美元。")
        self.assertEqual(len([c for c in claims if c.text == "255"]), 1)

    def test_thousands_and_percent(self):
        claims = extract_claims("共 96,125 字，短句占比 72.7%。")
        texts = {c.text for c in claims}
        self.assertIn("96,125", texts)
        self.assertIn("72.7%", texts)


class TestCheck(unittest.TestCase):
    def test_pass_with_file_line_evidence(self):
        results = _check('“西泠五物”列在清单里。', ["第一行\n西泠五物：白木梭、白色丝履\n"])
        self.assertEqual(len(results), 1)
        self.assertTrue(results[0].passed)
        self.assertEqual(results[0].evidence, "s0.md:2")

    def test_invented_detail_fails(self):
        results = _check("共 255 美元。", ["两股约 254 美元。"])
        self.assertEqual(len(results), 1)
        self.assertFalse(results[0].passed)
        self.assertIsNone(results[0].evidence)

    def test_paraphrase_fails(self):
        results = _check('“白木梳子”出现了。', ["西泠五物：白木梭。"])
        self.assertFalse(results[0].passed)

    def test_number_must_match_exactly(self):
        results = _check("96,125 字。", ["A 面正文 96,125 字。", "另一处 96,124 字。"])
        self.assertTrue(results[0].passed)

    def test_empty_draft_passes(self):
        self.assertEqual(_check("没有可核查的主张。", ["原文。"]), [])


if __name__ == "__main__":
    unittest.main()
