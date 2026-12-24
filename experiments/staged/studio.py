"""Repeat the six paired tests through Unsloth Studio on a local SSH tunnel."""
import argparse
import http.client
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from experiments.pilot.protocol import DATA, digest
from .protocol import CONDITIONS, run_case
from .retrieve import HERE, inputs
from .score import compare, counts, evaluate, load

MODELS = {
    "llama32": "ollama/llama3.2:latest",
    "qwen": "ollama/qwen:latest",
    "qwen38": "ollama/qwen3.8:latest",
}
CHECKPOINTS = {item["model"].split("/")[1]: item for item in load(HERE / "checkpoints.json")}
SWITCHER = Path.home() / "windows-inference/switch-model.py"


def verify_inventory(inventory, checkpoint):
    row, = [item for item in inventory["models"] if item["model"] == checkpoint["model"]]
    if not row["switchable"] or any(row[k] != checkpoint[k] for k in
                                    ("digest", "quantization", "size_bytes", "parameter_size")):
        raise ValueError(f"Windows inventory differs for {checkpoint['model']}")


def check_live(checkpoint):
    inventory = subprocess.check_output([sys.executable, SWITCHER, "--list"])
    verify_inventory(json.loads(inventory), checkpoint)

SETTINGS = dict(temperature=0, seed=42, max_tokens=384, stream=False,
                enable_tools=False, mcp_enabled=False)


def settings(model):
    return dict(SETTINGS, enable_thinking=False) if model == MODELS["qwen38"] else SETTINGS


def api(route, body=None):
    # Keep the bearer key on loopback. Never follow redirects or use proxy settings.
    secret = os.environ.get("OPENAI_API_KEY")
    if not secret or os.environ.get("OPENAI_BASE_URL") != "http://127.0.0.1:18888/v1":
        raise SystemExit("Run through ~/.local/bin/unsloth-run")
    conn = http.client.HTTPConnection("127.0.0.1", 18888, timeout=1800)
    try:
        conn.request("GET" if body is None else "POST", "/v1/" + route,
                     json.dumps(body) if body is not None else None,
                     {"Authorization": "Bearer " + secret, "Content-Type": "application/json"})
        response = conn.getresponse()
        data = response.read()
        if response.status != 200:
            raise SystemExit(f"{route} HTTP {response.status} {response.reason}")
        return json.loads(data)
    finally:
        conn.close()


def response_mode(model):
    return "prompt_schema" if model.startswith("ollama/phi3:") else "json_schema"


def build_body(payload, model):
    schema = payload["response_format"]["schema"]
    fmt = dict(type="json_schema", json_schema=dict(name="extraction", strict=True, schema=schema))
    body = dict(settings(model), model=model, messages=payload["messages"])
    if response_mode(model) == "prompt_schema":
        instructions = ("\nReturn only JSON without Markdown. Use exact field names and types. "
                        "Use JSON null, never the string null. Follow this schema exactly:\n" +
                        json.dumps(schema, separators=(",", ":"), ensure_ascii=False))
        system, user = payload["messages"]
        body["messages"] = [dict(system, content=system["content"] + instructions), user]
    else:
        body["response_format"] = fmt
    return body


def complete(payload, model):
    body = build_body(payload, model)
    start = time.monotonic()
    reply = api("chat/completions", body)
    choice = reply["choices"][0]
    result = dict(raw=choice["message"]["content"], finish=choice["finish_reason"],
                usage=reply.get("usage"), served=reply.get("model"),
                seconds=round(time.monotonic() - start, 3))
    if response_mode(model) == "prompt_schema":
        result["wire_prompt"] = digest(body["messages"])
    return result


def experiment(model, folder, generate=None):
    baseline = load(HERE / "run.json")
    reference = compare(baseline)
    plan = load(HERE / "plan.json")
    manifest = load(DATA / "manifest.json")
    rows = []
    for i, (key, spans) in enumerate(inputs(plan, manifest, DATA / "raw")):
        locations = {k: {a: b for a, b in v.items() if a != "text"} for k, v in spans.items()}
        if locations != baseline["cases"][key]["spans"]:
            raise ValueError(f"{key} input differs from baseline")
        row = dict(expected=reference[key]["expected"])
        for arm in list(CONDITIONS)[::(-1 if i % 2 else 1)]:
            def call(stage, payload):
                path = folder / f"{i}-{arm}-{stage}.json"
                meta = dict(model=model, key=key, arm=arm, stage=stage, prompt=digest(payload),
                            settings=settings(model), format=response_mode(model))
                if model.removeprefix("ollama/") in CHECKPOINTS:
                    meta["digest"] = CHECKPOINTS[model.removeprefix("ollama/")]["digest"]
                if path.exists():
                    saved = load(path)
                    if saved["meta"] != meta:
                        raise ValueError(f"Different request at {path}")
                    return saved["reply"]
                if generate is None:
                    raise ValueError(f"Missing reply at {path}")
                reply = generate(payload, model)
                with path.open("x", encoding="utf-8") as file:
                    json.dump(dict(meta=meta, reply=reply), file, ensure_ascii=False, indent=2)
                    file.write("\n")
                print(key, arm, stage, reply["finish"], flush=True)
                return reply

            result = run_case(arm, plan[key]["question"], spans, call)
            row[arm] = evaluate(result["calls"], row["expected"], reference[key]["citations"])
        rows.append(row)
    return {arm: counts(rows, arm) for arm in CONDITIONS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["list", "run", "score"])
    parser.add_argument("model", nargs="?", choices=[*MODELS, *CHECKPOINTS])
    parser.add_argument("--out", type=Path, default=DATA / "raw/studio")
    args = parser.parse_args()
    if args.action == "list":
        for m in api("models")["data"]:
            print(m["id"], m.get("loaded"))
        return
    if not args.model:
        parser.error("Choose a model")
    checkpoint = CHECKPOINTS.get(args.model)
    model = checkpoint["model"] if checkpoint else MODELS[args.model]
    folder = args.out / args.model
    if args.action == "run":
        if checkpoint:
            check_live(checkpoint)
        ids = [m["id"] for m in api("models")["data"] if m.get("loaded")]
        if model not in ids:
            raise SystemExit(f"Check loaded model before inference. Loaded IDs {ids}")
        folder.mkdir(parents=True, exist_ok=True)
    print(json.dumps(experiment(model, folder, complete if args.action == "run" else None), indent=2))


if __name__ == "__main__":
    main()
