"""Batch Qwen extraction and Mistral interpretation on the pinned six cases."""
import argparse
import json
from pathlib import Path
from urllib.parse import unquote

from .checkpoints import loaded, switch
from .protocol import parse, flags, request
from .studio import DATA, HERE, CHECKPOINTS, SETTINGS, check_live, complete, digest, inputs, load

QWEN = "qwen2.5:7b-instruct-q4_K_M"
MISTRAL = "mistral:7b-instruct-v0.3-q4_K_M"
STAGES = {"scope": QWEN, "result": QWEN, "interpretation": MISTRAL}
ARCHIVE = HERE / "hybrid.json"


def configuration():
    return dict(models={k: CHECKPOINTS[v]["model"] for k, v in STAGES.items()},
                digests={k: CHECKPOINTS[v]["digest"] for k, v in STAGES.items()},
                settings=SETTINGS, format="json_schema")


def generate(folder, runner=None, filename="hybrid.json"):
    folder.mkdir(exist_ok=True, parents=True)
    before = loaded()
    if len(before) != 1:
        raise ValueError("Check initial Studio model selection")
    current = None

    def call(i, stage, payload):
        nonlocal current
        checkpoint = CHECKPOINTS[STAGES[stage]]
        model = checkpoint["model"]
        path = folder / f"{i}-{stage}.json"
        meta = dict(model=model, digest=checkpoint["digest"], settings=SETTINGS, prompt=digest(payload))
        if path.exists():
            saved = load(path)
            if saved["meta"] != meta:
                raise ValueError(f"Different request at {path}")
            return saved["reply"]
        if model != current:
            check_live(checkpoint)
            switch(model)
            current = model
        reply = complete(payload, model)
        served = unquote(reply.pop("served")).replace(chr(92), "/")
        suffix = "/library/" + model.split("/")[1].replace(":", "/")
        if served != model and not served.lower().endswith(suffix.lower()):
            raise ValueError("Unexpected model in completion")
        with path.open("x", encoding="utf-8") as file:
            json.dump(dict(meta=meta, reply=reply), file, ensure_ascii=False)
        print(i, stage, reply["finish"], flush=True)
        return reply

    try:
        record = (runner or pipeline)(call)
        with (folder / filename).open("x", encoding="utf-8") as file:
            json.dump(record, file, ensure_ascii=False, indent=2)
            file.write("\n")
    finally:
        if loaded() != before:
            switch(before[0])


def pipeline(call):
    plan = load(HERE / "plan.json")
    spans = dict(inputs(plan, load(DATA / "manifest.json"), DATA / "raw"))
    baseline = load(HERE / "run.json")["cases"]
    cases = {key: {} for key in plan}
    drafts = {key: {} for key in plan}
    for stage in STAGES:
        for i, key in enumerate(plan):
            chunks = spans[key]
            loc = {label: {k: v for k, v in row.items() if k != "text"} for label, row in chunks.items()}
            if loc != baseline[key]["spans"]:
                raise ValueError(f"Changed PDF inputs for {key}")
            payload = request(plan[key]["question"], chunks, stage, drafts[key])
            reply = call(i, stage, payload)
            cases[key][stage] = dict(reply, prompt=digest(payload))
            parsed = parse(stage, reply)
            if parsed is not None:
                drafts[key].update(parsed)
    return dict(config=configuration(), cases=cases,
                flags={key: flags(drafts[key], spans[key]) for key in plan})


def verify(record):
    keys = list(load(HERE / "plan.json"))
    replay = pipeline(lambda i, stage, payload: record["cases"][keys[i]][stage])
    if replay != record:
        raise ValueError("Hybrid inputs, settings or flags changed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, help="Local output directory for a live run")
    args = parser.parse_args()
    if args.run:
        generate(args.run)
    else:
        verify(load(ARCHIVE))
