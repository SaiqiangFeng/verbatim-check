"""Tests for ratio checking. Run: python -m unittest discover -s tests -v"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from verbatim_check.ratios import check_comparison, extract_comparisons  # noqa: E402


class TestRatios(unittest.TestCase):
    def test_quarter_passes(self):
        # The Musk draft's exact case: 255/1000 = 25.5% is 2% off a
        # claimed quarter, inside the 5% tolerance.
        comps = extract_comparisons("2股约255美元，也就联邦1000美元启动金的四分之一。")
        self.assertEqual(len(comps), 1)
        self.assertEqual((comps[0].part, comps[0].whole, comps[0].claimed), (255.0, 1000.0, 0.25))
        passed, actual = check_comparison(comps[0])
        self.assertTrue(passed)
        self.assertAlmostEqual(actual, 0.255)

    def test_half_fails(self):
        comps = extract_comparisons("255美元是1000美元的一半。")
        self.assertEqual(len(comps), 1)
        passed, actual = check_comparison(comps[0])
        self.assertFalse(passed)
        self.assertAlmostEqual(actual, 0.255)

    def test_third_fails(self):
        comps = extract_comparisons("255美元是1000美元的三分之一。")
        passed, _ = check_comparison(comps[0])
        self.assertFalse(passed)

    def test_percent_passes(self):
        comps = extract_comparisons("96,125字占384,500字的25%。")
        self.assertEqual(len(comps), 1)
        passed, actual = check_comparison(comps[0])
        self.assertTrue(passed)
        self.assertAlmostEqual(actual, 0.25)

    def test_percent_fails(self):
        comps = extract_comparisons("64秒占90秒的50%。")
        passed, actual = check_comparison(comps[0])
        self.assertFalse(passed)
        self.assertAlmostEqual(actual, 64 / 90)

    def test_double_passes(self):
        comps = extract_comparisons("200是100的两倍。")
        passed, actual = check_comparison(comps[0])
        self.assertTrue(passed)
        self.assertAlmostEqual(actual, 2.0)

    def test_no_fraction_word_no_comparison(self):
        self.assertEqual(extract_comparisons("共 255 美元，1000 字。"), [])

    def test_single_number_skipped(self):
        self.assertEqual(extract_comparisons("只有 255 美元的四分之一。"), [])

    def test_duplicate_line_checked_once(self):
        draft = "255美元是1000美元的四分之一。\n255美元是1000美元的四分之一。"
        self.assertEqual(len(extract_comparisons(draft)), 1)


if __name__ == "__main__":
    unittest.main()
