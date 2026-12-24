"""Exercise source parsing and paired extraction without the original papers or model."""
import json
import unittest
from unittest.mock import patch

from scripts.passages import passage
from scripts.results import basins, correlation, growth, resolve, within_lakes
from experiments.staged.protocol import fields, run_case
from experiments.staged.retrieve import HERE
from experiments.staged.score import compare, covering, evaluate, expected_fields, load
from experiments.staged.worksheet import worksheet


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


class StagedTests(unittest.TestCase):
    def test_new_study_needs_no_application_entries(self):
        task = {"question": "Do fish decline?", "context": "survey fish", "evidence": "density"}
        with patch("experiments.staged.retrieve.sha", return_value="sample"), \
             patch("experiments.staged.retrieve.pages_from_pdf", return_value=[["Survey of fish."], ["Density = 5.3"]]):
            record, = worksheet({"other/coast": task}, {"other": {"file": "file.pdf", "sha256": "sample"}}, HERE)
        self.assertEqual(record["excerpts"]["A"]["page"], 2)
        self.assertEqual(record["review"]["status"], "pending")
        self.assertIsNone(record["review"]["E"]["verdict"])
        self.assertNotIn("drafts", record)

    def test_stage_inputs_and_invalid_outputs(self):
        prompts = {}

        def complete(stage, request):
            prompts[stage] = request["messages"][-1]["content"]
            values = {key: None for key in fields(stage)}
            if stage == "scope":
                values["predictor"] = "Example draft"
            if stage == "result":
                values["value"] = 0.123
            return {"raw": json.dumps(values), "finish": "length" if stage == "result" else "stop"}

        result = run_case("staged", "Which result?", {"A": {"page": 2, "text": "Shared input"}}, complete)
        self.assertNotIn("Example draft", prompts["scope"])
        self.assertIn("Example draft", prompts["result"])
        self.assertNotIn("0.123", prompts["interpretation"])
        self.assertIn("missing result", result["flags"])
        expected = expected_fields({"statistic": "R2", "inference": "treatment", "value": .123,
                                    "unit": "g/g", "n": None, "p": None, "verdict": "Neutral"})
        scored = evaluate(result["calls"], expected, ["A"])
        self.assertEqual(scored["invalid"], ["result"])
        self.assertFalse(scored["matches"]["n"])
        self.assertEqual(expected["statistic_unit"], "unitless")
        self.assertEqual(expected["response_unit"], "g/g")

    def test_full_span_required_and_archive_complete(self):
        spans = {"A": {"page": 1, "first": 5, "last": 9}, "B": {"page": 2, "first": 5, "last": 10}}
        self.assertEqual(covering(spans, [2, 5, 10]), ["B"])
        self.assertEqual(covering(spans, [1, 5, 10]), [])
        archive = load(HERE / "run.json")
        self.assertEqual(len(compare(archive)), 6)
        del archive["cases"]["gu/growth"]["staged"]["calls"]["scope"]
        with self.assertRaisesRegex(ValueError, "missing or extra"):
            compare(archive)
