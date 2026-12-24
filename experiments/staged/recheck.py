"""Measure source correction on saved responses, without changing any verdict."""
import json

from scripts.passages import pages_from_pdf
from .studio_report import ARCHIVE, score
from .hybrid import ARCHIVE as HYBRID
from .validated import DATA, HERE, evidence, inputs, load
from .score import compare, counts, evaluate


def recheck():
    plan = load(HERE / "plan.json")
    manifest = load(DATA / "manifest.json")
    reference = compare(load(HERE / "run.json"))
    model = load(ARCHIVE / "qwen38.json")
    score(model, "ollama/qwen3.8:latest")
    hybrid = load(HYBRID)
    pages = {p: pages_from_pdf(DATA / "raw" / manifest[p]["file"])
             for p in {key.split("/")[0] for key in plan}}
    rows = []
    for key, spans in inputs(plan, manifest, DATA / "raw"):
        expected = reference[key]["expected"]
        citations = reference[key]["citations"]
        row = dict(expected=expected)
        for arm in ("single", "staged", "hybrid"):
            calls = hybrid["cases"][key] if arm == "hybrid" else model["cases"][key][arm]
            raw = row[arm] = evaluate(calls, expected, citations)
            if raw["invalid"]:
                raise ValueError(f"{key} {arm} missing response")
            packet, _ = evidence(key, pages[key.split("/")[0]], spans, raw["answer"])
            stage = "all" if arm == "single" else "result"
            corrected = json.loads(calls[stage]["raw"])
            corrected.update(packet["result"])
            copy = dict(calls, **{stage: dict(raw=json.dumps(corrected), finish="stop")})
            row[arm + "_checked"] = evaluate(copy, expected, citations)
        rows.append(row)
    for arm in ("single", "staged", "hybrid"):
        for suffix in ("", "_checked"):
            print(arm + suffix, counts(rows, arm + suffix))


if __name__ == "__main__":
    recheck()
