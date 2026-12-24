"""Exercise source parsing and paired extraction without the original papers or model."""
import json
import unittest
from unittest.mock import patch

from scripts.passages import passage
from scripts.results import basins, correlation, growth, resolve, within_lakes


class SourceTests(unittest.TestCase):
    def test_parse_alternative_values_and_reject_ambiguous_result(self):
        text = passage(["n ¼ 40, r ¼ \x020.123, P , 0.001"])
        row = correlation(text)
        self.assertEqual(row, {"n": 40, "r": -0.123, "p": "0.001", "comparisonP": "< 0.001"})
        with self.assertRaisesRegex(ValueError, "found 2"):
            correlation(text + " " + text)
        self.assertEqual(resolve([{"$result": "lake.r"}], {"lake": {"values": row}}), [-0.123])
        with self.assertRaises(KeyError):
            resolve({"$result": "other.r"}, {"lake": {"values": row}})

    def test_resistance_row_preserves_sign_and_threshold(self):
        text = passage(["Hypotheses (n ¼ 46) Biotic acceptance hypothesis Number of native species 0.200 0.100",
                        "Biotic resistance hypothesis Number of native species –0.120 0.300",
                        "* p , 0.005 (Bonferroni correction)"])
        row = basins(text)
        self.assertEqual(row["resistance"]["rho"], -0.12)
        self.assertEqual(row["rule"], "p < 0.005")
        with self.assertRaisesRegex(ValueError, "resistance"):
            basins(text.replace("resistance", "acceptance"))

    def test_counts_and_derived_values(self):
        text = ("significantly correlated in 9 of the 15 lakes. Correlation was negative in 2 lakes. "
                "Correlation was positive in seven lakes.")
        self.assertEqual(within_lakes(text)["inconclusive"], 6)
        with self.assertRaisesRegex(ValueError, "directions"):
            within_lakes(text.replace("9 of", "10 of"))

    def test_growth_means_and_anova_are_distinct_from_regression(self):
        text = ("F (4, 16) = 15.55, P < 0.01 one-, two-, three-, four- and five-species "
                "1.90 ± 0.20, 1.15 ± 0.27, 0.85 ± 0.15, 0.66 ± 0.09 and 0.41 ± 0.04 "
                "F = 37.10, P = 0.002, R2 = 0.601")
        self.assertEqual(growth(text)["r2"], .601)
        self.assertEqual(growth(text)["anova"]["f"], 15.55)
        with self.assertRaisesRegex(ValueError, "growth means"):
            growth(text.replace("0.41 ± 0.04", ""))
