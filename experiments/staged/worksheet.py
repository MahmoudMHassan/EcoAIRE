"""Print local review material for any plan, with optional model drafts."""
import argparse
import json
from pathlib import Path

from experiments.pilot.protocol import DATA
from .protocol import CONDITIONS, parse
from .retrieve import HERE, inputs
from .run import run


def draft(result):
    fields = {}
    invalid = []
    for stage, call in result["calls"].items():
        row = parse(stage, call)
        if row is None:
            invalid.append(stage)
        else:
            fields.update(row)
    return {
        "H": fields.get("prediction"),
        "O": {k: fields.get(k) for k in ("predictor", "response")},
        "C": {k: fields.get(k) for k in ("sample", "design", "context_source")},
        "E": {k: fields.get(k) for k in ("statistic", "value", "statistic_unit", "response_unit",
                                         "n", "p", "evidence_source", "verdict", "reason")},
        "invalid": invalid,
        "flags": result["flags"],
    }


def worksheet(plan, manifest, raw, answers=None):
    if answers is not None:
        run(plan, manifest, raw, replay=answers)
    for key, spans in inputs(plan, manifest, raw):
        source = manifest[key.split("/")[0]]
        record = {
            "test": key,
            "source": source,
            "question": plan[key]["question"],
            "excerpts": spans,
            "review": {
                "H": {"authorClaim": None, "prediction": None, "wording": None,
                      "expectedDirection": None, "stage": None, "refs": []},
                "O": {"predictor": None, "outcome": None, "unit": None, "denominator": None, "refs": []},
                "C": {"setting": None, "design": None, "sampleUnit": None, "adjustments": None,
                      "inference": None, "refs": []},
                "E": {"statistic": None, "value": None, "statisticUnit": None, "n": None, "p": None,
                      "uncertainty": None, "direction": None, "criterion": None, "calculation": None,
                      "verdict": None, "reason": None, "limitation": None, "refs": []},
                "authorConclusion": None, "workbookLabel": None,
                "reviewer": None, "date": None, "unresolved": [], "status": "pending"
            }
        }
        if answers is not None:
            record["drafts"] = {name: draft(answers["cases"][key][name]) for name in CONDITIONS}
        yield record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=HERE / "plan.json")
    parser.add_argument("--manifest", type=Path, default=DATA / "manifest.json")
    parser.add_argument("--raw", type=Path, default=DATA / "raw")
    parser.add_argument("--run", type=Path, help="Include both unverified drafts after independent annotation")
    parser.add_argument("--out", type=Path, help="Write a new file, leaving any existing review untouched")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    answers = json.loads(args.run.read_text(encoding="utf-8")) if args.run else None
    body = json.dumps(list(worksheet(plan, manifest, args.raw, answers)), indent=2, ensure_ascii=False)
    if args.out:
        try:
            with args.out.open("x", encoding="utf-8") as file:
                file.write(body + "\n")
        except FileExistsError:
            parser.error("Choose a new file to preserve the existing review")
    else:
        print(body)
