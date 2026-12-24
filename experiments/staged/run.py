"""Generate or verify a paired run. Inference has no access to the app's reference answers."""
import argparse
import json
import subprocess
from pathlib import Path

from experiments.pilot.protocol import DATA, digest, read, sha
from scripts import passages
from . import protocol, retrieve
from .retrieve import HERE, inputs


def load_model(model, weights):
    import llama_cpp

    if llama_cpp.__version__ != model["runtime"] or sha(weights) != model["sha256"]:
        raise ValueError("Unexpected llama-cpp-python version or weights")
    engine = llama_cpp.Llama(model_path=str(weights), **model["init"])

    def complete(stage, payload):
        engine.reset()
        result = engine.create_chat_completion(**payload, **model["generation"])
        choice = result["choices"][0]
        return dict(raw=choice["message"]["content"], finish=choice["finish_reason"], usage=result["usage"])

    return complete


def configuration(plan, manifest):
    model = read("model.json")
    model["generation"]["max_tokens"] = 384
    sources = {key.split("/")[0] for key in plan}
    code = [Path(module.__file__) for module in (protocol, retrieve, passages)] + [Path(__file__)]
    return dict(model=model, plan=digest(plan), sources={sid: manifest[sid]["sha256"] for sid in sorted(sources)},
                code={path.name: sha(path) for path in code})


def run(plan, manifest, raw, *, replay=None, weights=None):
    if not plan:
        raise ValueError("Supply at least one extraction question")
    config = configuration(plan, manifest)
    if replay is not None and config != replay["config"]:
        raise ValueError("Run settings, inputs or code changed")
    if replay is None:
        complete = load_model(config["model"], weights)
    cases = {}
    for index, (key, spans) in enumerate(inputs(plan, manifest, raw)):
        locations = {label: {k: v for k, v in row.items() if k != "text"} for label, row in spans.items()}
        case = cases[key] = {"spans": locations}
        order = list(protocol.CONDITIONS)
        if index % 2:
            order.reverse()
        for condition in order:
            if replay is not None:
                saved = replay["cases"][key][condition]["calls"]
                complete = lambda stage, payload: saved[stage]
            case[condition] = protocol.run_case(condition, plan[key]["question"], spans, complete)
            if replay is None:
                calls = case[condition]["calls"]
                print(key, condition, " ".join(call["finish"] for call in calls.values()), flush=True)
    if replay is not None and cases != replay["cases"]:
        raise ValueError("Reconstructed PDF passages or prompts differ from this run")
    version = subprocess.check_output(["pdftotext", "-v"], stderr=subprocess.STDOUT, text=True).splitlines()[0]
    return dict(config=config, poppler=version, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="New run JSON file")
    mode.add_argument("--verify", type=Path, help="Reconstruct all inputs from PDFs and recorded drafts")
    parser.add_argument("--plan", type=Path, default=HERE / "plan.json")
    parser.add_argument("--manifest", type=Path, default=DATA / "manifest.json")
    parser.add_argument("--raw", type=Path, default=DATA / "raw")
    parser.add_argument("--weights", type=Path, default=DATA / "raw/models/qwen.gguf")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    if args.verify:
        run(plan, manifest, args.raw, replay=json.loads(args.verify.read_text(encoding="utf-8")))
        print("Reconstructed all selected passages and model requests.")
    else:
        if args.out.exists():
            parser.error("Choose a new file to preserve earlier trials")
        result = run(plan, manifest, args.raw, weights=args.weights)
        with args.out.open("x", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=2, allow_nan=False)
            file.write("\n")
