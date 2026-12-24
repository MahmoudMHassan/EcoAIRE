"""Exercise the Studio adapter offline with archived locations and model replies."""
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from experiments.staged.studio import CHECKPOINTS, HERE, digest, experiment, load, verify_inventory


class StudioTests(unittest.TestCase):
    def test_phi_strict_and_per_field_scores(self):
        from experiments.staged.phi import ARCHIVE, TAG, MODEL, DIGEST, filename, partial, score, counts
        record = load(ARCHIVE / filename(TAG))
        self.assertEqual(record["digest"], DIGEST)
        rows = list(score(record, MODEL).values())
        self.assertEqual(counts(rows, "single")["All fields"], "0/54")
        self.assertEqual(counts(rows, "staged")["All fields"], "3/54")
        self.assertEqual(partial(record, "single"), (19, 44, 0))
        self.assertEqual(partial(record, "staged"), (3, 8, 4))

    def test_hybrid_model_assignment_and_replay(self):
        from experiments.staged.hybrid import ARCHIVE, MISTRAL, QWEN, STAGES
        from experiments.staged.hybrid_report import render
        self.assertEqual(STAGES, {"scope": QWEN, "result": QWEN, "interpretation": MISTRAL})
        record = load(ARCHIVE)
        self.assertEqual(render(record), (HERE / "hybrid.md").read_text(encoding="utf-8"))
        record["config"]["digests"]["interpretation"] = "different"
        with self.assertRaises(ValueError):
            render(record)

    def test_pinned_inventory(self):
        self.assertEqual(len(CHECKPOINTS), 4)
        for row in CHECKPOINTS.values():
            self.assertEqual(row["quantization"], "Q4_K_M")
            verify_inventory({"models": [row]}, row)
            with self.assertRaises(ValueError):
                verify_inventory({"models": [dict(row, digest="changed")]}, row)

    def test_replay_resume_and_model_isolation(self):
        baseline = load(HERE / "run.json")
        full = os.environ.get("ECOAIRE_VERIFY_SOURCES") == "1"
        if not full:
            # Exercise the cache without copying passage text into Git.
            spans = [
                (key, {label: dict(span, text=span["sha256"]) for label, span in case["spans"].items()})
                for key, case in baseline["cases"].items()
            ]
            self.enterContext(patch("experiments.staged.studio.inputs", return_value=spans))
        calls = iter(call for case in baseline["cases"].values()
                     for arm in case if arm != "spans" for call in case[arm]["calls"].values())
        prompts = []

        def replay(payload, model):
            prompts.append(digest(payload))
            call = next(calls)
            if full:
                self.assertEqual(call["prompt"], prompts[-1])
            return call

        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            folder = Path(tmp)
            scores = experiment("fixture", folder, replay)
            self.assertEqual(len(prompts), 24)
            self.assertCountEqual(prompts, [load(p)["meta"]["prompt"] for p in folder.glob("*.json")])
            self.assertEqual(scores["single"]["All fields"], "17/54")
            self.assertEqual(scores["staged"]["All fields"], "22/54")
            self.assertEqual(experiment("fixture", folder), scores)
            with self.assertRaisesRegex(ValueError, "Different request"):
                experiment("another", folder)
