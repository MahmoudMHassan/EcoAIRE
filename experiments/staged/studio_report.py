"""Archive completed Windows trials and score the public copies offline."""
import argparse
import json
import re
from urllib.parse import unquote

from experiments.pilot.metrics import canonical
from .protocol import run_case
from .studio import build_body, digest, response_mode
from .retrieve import inputs
from .studio import CHECKPOINTS, CONDITIONS, DATA, HERE, MODELS, settings, compare, counts, evaluate, experiment, load

ARCHIVE = HERE / "windows"
PINNED = {name: row["model"] for name, row in CHECKPOINTS.items()}


def filename(name):
    return name.replace(":", "-") + ".json"


def archive(name):
    model = (PINNED if name in PINNED else MODELS)[name]
    folder = DATA / "raw/studio" / name
    experiment(model, folder)  # reconstruct every message from PDFs and recorded drafts
    calls = {}
    for path in sorted(folder.glob("*.json")):
        item = load(path)
        meta, reply = item["meta"], item["reply"]
        served = unquote(reply.pop("served")).replace("\\", "/")
        suffix = "/library/" + model.split("/")[1].replace(":", "/")
        if served != model and not served.lower().endswith(suffix.lower()):
            raise ValueError(f"Unexpected serving model at {path.name}")
        calls.setdefault(meta["key"], {}).setdefault(meta["arm"], {})[meta["stage"]] = dict(
            prompt=meta["prompt"], **reply)
    record = dict(model=model, settings=settings(model), format=response_mode(model), cases=calls)
    if name in PINNED:
        record["digest"] = CHECKPOINTS[name]["digest"]
    score(record, model)
    ARCHIVE.mkdir(exist_ok=True)
    with (ARCHIVE / filename(name)).open("x", encoding="utf-8") as file:
        json.dump(record, file, ensure_ascii=False, indent=2)
        file.write("\n")


def score(record, model):
    checkpoint = CHECKPOINTS.get(model.removeprefix("ollama/"))
    if checkpoint and record.get("digest") != checkpoint["digest"]:
        raise ValueError(f"{model} digest changed")
    baseline = load(HERE / "run.json")
    ref = compare(baseline)
    if (record["model"] != model or record["settings"] != settings(model)
            or record["format"] != response_mode(model) or record["cases"].keys() != ref.keys()):
        raise ValueError(f"{model} settings or cases changed")
    rows = {}
    for key, case in record["cases"].items():
        if case.keys() != CONDITIONS.keys():
            raise ValueError(f"Check arms for {key}")
        row = rows[key] = dict(expected=ref[key]["expected"])
        for arm, stages in CONDITIONS.items():
            calls = case[arm]
            if calls.keys() != set(stages):
                raise ValueError(f"Check calls for {key} {arm}")
            first = stages[0]
            if calls[first]["prompt"] != baseline["cases"][key][arm]["calls"][first]["prompt"]:
                raise ValueError(f"Initial prompt changed for {key} {arm}")
            row[arm] = evaluate(calls, row["expected"], ref[key]["citations"])
    return rows


def verify_prompts(record):
    plan = load(HERE / "plan.json")
    for key, spans in inputs(plan, load(DATA / "manifest.json"), DATA / "raw"):
        for arm, calls in record["cases"][key].items():
            def replay_call(stage, payload):
                if record["format"] == "prompt_schema":
                    messages = build_body(payload, record["model"])["messages"]
                    if digest(messages) != calls[stage]["wire_prompt"]:
                        raise ValueError(f"Wire prompt changed for {key} {arm}")
                return calls[stage]
            replay = run_case(arm, plan[key]["question"], spans, replay_call)
            if replay["calls"] != calls:
                raise ValueError(f"Prompt changed for {key} {arm}")


def p_prefix_matches(rows, arm):
    extra = 0
    for row in rows.values():
        value = row[arm]["answer"].get("p")
        if isinstance(value, str) and not row[arm]["matches"]["p"]:
            stripped = re.sub(r"^\s*[pP]\s*(?=[<=>])", "", value)
            extra += canonical("p", stripped) == canonical("p", row["expected"]["p"])
    return extra


def render(verify=False, pinned=False):
    lines = ["# Windows extraction trials", "",
             "The same six questions and retrieved excerpts went to each Studio model. "
             "Matches use the [original scoring rules](README.md#reading-the-scores). "
             "A missing or invalid call earns zero for its fields. "
             "Seconds include tunnel latency and exclude loading.", "",
             "The first two default qwen3.8 requests spent all 384 output tokens on reasoning. "
             "We stopped that attempt and repeated the six cases with reasoning disabled for this model. "
             "The table covers completed runs only. [Setup and limitations](README.md#repeat-on-windows-with-unsloth-studio)", "",
             "| Model | Arm | Fields | Non-null | Statistic | Value | Citation | Verdict | Complete records | Invalid calls | Seconds |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    details = []
    sensitivity = ["", "## Effect of a leading p", "",
                   "The original scorer expects the operator and number. This secondary check removes "
                   "only a leading p or P before an operator. For example, P = 0.96 becomes = 0.96. "
                   "The primary scores above remain unchanged.", "",
                   "| Model | Single matches out of 54 | Staged matches out of 54 |", "|---|---:|---:|"]
    if pinned:
        lines[0] = "# Four Q4_K_M checkpoints"
        lines[4] = ("The Windows switcher verified the [Ollama digests](checkpoints.json) before inference. "
                    "Each model received 24 requests. The six cases were known when designing the prompts. "
                    "Scores measure agreement with the AI-assisted reference.")
    for name, model in (PINNED if pinned else MODELS).items():
        record = load(ARCHIVE / filename(name))
        rows = score(record, model)
        if verify:
            verify_prompts(record)
        adjusted = [sum(sum(r[arm]["matches"].values()) for r in rows.values()) +
                    p_prefix_matches(rows, arm) for arm in CONDITIONS]
        sensitivity.append(f"| {model} | {adjusted[0]} | {adjusted[1]} |")
        for arm in CONDITIONS:
            totals = counts(list(rows.values()), arm)
            fields = ["All fields", "Non-null fields", "statistic", "value", "evidence_source",
                      "verdict", "All nine in one test"]
            invalid = sum(len(r[arm]["invalid"]) for r in rows.values())
            seconds = sum(c["seconds"] for case in record["cases"].values() for c in case[arm].values())
            lines.append(f"| [{model}](windows/{filename(name)}) | {arm} | " +
                         " | ".join(totals[f] for f in fields) + f" | {invalid} | {seconds:.1f} |")
        details += ["", f"## {model}", "", "| Test | Reference | Single | Staged |", "|---|---|---|---|"]
        for key, row in rows.items():
            values = [row["expected"], *(row[arm]["answer"] for arm in CONDITIONS)]
            cells = [f"{v.get('statistic') or '—'} {v.get('value') if v.get('value') is not None else '—'} "
                     f"· {v.get('verdict') or '—'}" for v in values]
            details.append(f"| {key} | " + " | ".join(cells) + " |")
    return "\n".join(lines + sensitivity + details) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--archive", choices=[*MODELS, *PINNED])
    parser.add_argument("--pinned", action="store_true")
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.archive:
        archive(args.archive)
    elif args.check or args.verify:
        report = HERE / ("checkpoints.md" if args.pinned else "windows.md")
        if render(args.verify, args.pinned) != report.read_text(encoding="utf-8"):
            raise SystemExit("Studio report changed")
        print("Verified Windows report" + (" and all model requests." if args.verify else "."))
    else:
        print(render(pinned=args.pinned), end="")
