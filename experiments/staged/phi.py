"""Use the Windows switcher to run Phi-3 Mini on the six paired questions."""
import json
import subprocess
import sys
from jsonschema import Draft202012Validator

from .protocol import schema
from .score import compare, canonical
from .checkpoints import loaded, switch
from .studio import DATA, HERE, SWITCHER, api, complete, experiment, CHECKPOINTS
from .studio_report import ARCHIVE, PINNED, archive, filename, load, score, verify_prompts, counts

TAG = "phi3:3.8b-mini-4k-instruct-q4_K_M"
MODEL = "ollama/" + TAG
DIGEST = "d5ea514251bf95029d4df96a15db5566a5b5a17e3bfada1ac6faf354a62b524d"


def partial(record, arm):
    """Diagnostic only. Preserve field types and exact values, without repairing malformed JSON."""
    ref = compare(load(HERE / "run.json"))
    matches = eligible = truncated = 0
    for key, case in record["cases"].items():
        target = ref[key]
        for stage, call in case[arm].items():
            if call["finish"] != "stop":
                truncated += 1
                continue
            try:
                obj = json.loads(call["raw"])
            except ValueError:
                continue
            if not isinstance(obj, dict):
                continue
            properties = schema(stage)["properties"]
            for field, value in obj.items():
                if field not in properties or field not in target["expected"]:
                    continue
                if not Draft202012Validator(properties[field]).is_valid(value):
                    continue
                eligible += 1
                if field == "evidence_source":
                    matches += value in target["citations"]
                else:
                    matches += canonical(field, value) == canonical(field, target["expected"][field])
    return matches, eligible, truncated


def inventory():
    rows = json.loads(subprocess.check_output([sys.executable, SWITCHER, "--list"]))["models"]
    return next((r for r in rows if r["model"] == MODEL), None)


def main():
    path = ARCHIVE / filename(TAG)
    if not path.exists():
        row = inventory()
        if row is None:
            subprocess.run([sys.executable, SWITCHER, "--pull", TAG, "--wait"], check=True)
            row = inventory()
        if (not row or not row["switchable"] or row["quantization"] != "Q4_K_M"
                or row["digest"] != DIGEST):
            raise SystemExit("Check Phi-3 Mini tag, digest and availability")
        CHECKPOINTS[TAG] = row
        PINNED[TAG] = MODEL
        api("models")
        before = loaded()
        if len(before) > 1:
            raise SystemExit("Multiple models are already loaded")
        try:
            if MODEL not in before:
                switch(MODEL)
            folder = DATA / "raw/studio" / TAG
            folder.mkdir(parents=True, exist_ok=True)
            experiment(MODEL, folder, complete)
            archive(TAG)
        finally:
            if before and loaded() != before:
                switch(before[0])
    record = load(path)
    if record["digest"] != DIGEST:
        raise ValueError("Check archived Phi-3 Mini digest")
    verify_prompts(record)
    rows = list(score(record, MODEL).values())
    for arm in ("single", "staged"):
        invalid = sum(len(row[arm]["invalid"]) for row in rows)
        print(arm, counts(rows, arm), "invalid", invalid, "partial (matched, usable, truncated)", partial(record, arm))


if __name__ == "__main__":
    main()
