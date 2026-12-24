"""Verify regression identity and distinguish repaired fields from model answers."""
import unittest

from experiments.staged.validation_report import ARCHIVE, DATA, HERE, audit, evaluate_record, load


class ValidationTests(unittest.TestCase):
    def test_regression_identity(self):
        gu = load(DATA / "processed/results.json")["gu"]
        good = "Growth decreased (R² = 0.673, F = 39.02, p < 0.001)."
        self.assertEqual(audit(good, "growth", gu), [])
        self.assertEqual(audit(good.replace("R² =", "R² value of"), "growth", gu), [])
        self.assertIn("wrong r2", audit(good.replace("R² = 0.673", "R² of 0.798"), "growth", gu))
        self.assertEqual(audit("R2 = 0.458, F = 11.83, P = 0.004", "mass", gu), [])
        self.assertIn("wrong p", audit(good.replace("<", "="), "growth", gu))
        self.assertIn("wrong f", audit(good.replace("39.02", "11.83"), "growth", gu))
        self.assertIn("missing r2", audit("Decline", "growth", gu))
        self.assertIn("other regression: share", audit(good + " R2 = .798", "growth", gu))
        old = load(HERE / "hybrid.json")["cases"]["gu/growth"]["interpretation"]["raw"]
        self.assertIn("other regression: share", audit(old, "growth", gu))

    def test_corrections_are_auditable(self):
        record = load(ARCHIVE)
        rows, _ = evaluate_record(record)
        mass = rows["gu/survey"]
        self.assertEqual(mass["Validated"]["answer"]["p"], "= 0.004")
        self.assertEqual(mass["Raw"]["answer"]["verdict"], mass["Validated"]["answer"]["verdict"])
        self.assertIsNone(rows["gu/growth"]["Validated"]["answer"]["n"])
        record["evidence"]["gu/survey"]["result"]["value"] = 0.798
        with self.assertRaisesRegex(ValueError, "Unexplained correction"):
            evaluate_record(record)
