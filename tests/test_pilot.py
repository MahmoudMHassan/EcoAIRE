"""Offline-only checks. No PDF, model weights, server or credentials required."""
import json
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

from experiments.pilot.metrics import evaluate
from experiments.pilot.protocol import HERE, messages, read
from experiments.pilot.score import render, responses


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.gold = read("reference.json")["gu/growth"]

    def score(self, **edits):
        row = dict(self.gold, **edits)
        return evaluate({"raw":json.dumps(row), "finish":"stop"}, self.gold)[0]

    def test_scoring_rules(self):
        self.assertEqual(self.score(p="< 0.0010",locator="Figure 6")["exact"], (9,9))
        self.assertEqual(self.score(p="=0.001")["p"], (0,1))
        self.assertEqual(self.score(p="0.001")["p"], (0,1))
        self.assertEqual(self.score(value=.863)["value"], (0,1))
        self.assertEqual(self.score(n=21)["unavailable"], (0,1))
        self.assertEqual(self.score(value=None)["missed"], (1,1))
        self.assertEqual(self.score(inference="richness_causes")["unsupported"], (1,1))
        self.gold = read("reference.json")["leprieur/basins"]
        self.assertEqual(self.score(inference="treatment")["unsupported"], (1,1))
        self.assertEqual(self.score(value=.093)["value"], (0,1))

    def test_no_credit_for_broken_outputs(self):
        for raw,finish in [("{","stop"),("{}", "stop"),(json.dumps(self.gold),"length")]:
            result,errors = evaluate({"raw":raw,"finish":finish}, self.gold)
            self.assertEqual(result["invalid"],(1,1))
            self.assertEqual(result["exact"],(0,9))
            self.assertEqual(len(errors),9)

    def test_prompt_pair(self):
        for key in read("tasks.json"):
            zero,one = (messages(key,"Fixture",c) for c in ("zero","one"))
            self.assertEqual(zero,[one[0],one[-1]])
            self.assertEqual([x["role"] for x in one],["system","user","assistant","user"])
            self.assertEqual(json.loads(one[2]["content"]),read("example.json")["answer"])

    def test_missing_run(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,"Missing outputs"):
                responses(Path(tmp))

    def test_saved_report(self):
        self.assertEqual(render(HERE/"outputs"),(HERE/"results.md").read_text(encoding="utf-8"))
