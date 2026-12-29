"""Compare the mixed pipeline with both pinned individual deployments."""
import argparse

from .hybrid import ARCHIVE, HERE, QWEN, MISTRAL, STAGES, configuration, load, verify
from .score import compare, evaluate, counts
from .studio_report import ARCHIVE as SOLO, filename, score


def render(record):
    ref = compare(load(HERE / "run.json"))
    if record["config"] != configuration() or record["cases"].keys() != ref.keys():
        raise ValueError("Check hybrid settings and case inventory")
    runs = {name: load(SOLO / filename(name)) for name in (QWEN, MISTRAL)}
    rows = {k: {"expected": v["expected"]} for k, v in ref.items()}
    times = {}
    for model, label in [(QWEN, "Qwen"), (MISTRAL, "Mistral")]:
        run = runs[model]
        solo = score(run, "ollama/" + model)
        for arm in ("single", "staged"):
            name = f"{label} {arm}"
            times[name] = sum(c["seconds"] for v in run["cases"].values() for c in v[arm].values())
            for key, row in rows.items():
                row[name] = solo[key][arm]
    same = 0
    times["Hybrid"] = 0
    for key, case in record["cases"].items():
        if case.keys() != STAGES.keys():
            raise ValueError(f"Missing or extra stage for {key}")
        for stage in ("scope", "result"):
            original = runs[QWEN]["cases"][key]["staged"][stage]
            same += all(case[stage][f] == original[f] for f in ("raw", "finish", "prompt"))
        rows[key]["Hybrid"] = evaluate(case, ref[key]["expected"], ref[key]["citations"])
        times["Hybrid"] += sum(c["seconds"] for c in case.values())
    lines = ["# Qwen2.5 7B extraction with Mistral 7B v0.3 interpretation", "",
             "We ran 18 new calls on six tests from three papers. Qwen supplied scope and result. "
             "Mistral saw the same excerpts and the schema-valid Qwen drafts, marked unverified. "
             "Automatic flags were recorded without correcting answers. "
             "Both models used Q4_K_M, temperature 0, seed 42 and 384 output tokens per call.", "",
             f"Qwen repeated {same}/12 individual-run requests with identical prompt hashes, replies and stop reasons. "
             "The individual scores come from the [prior checkpoint trial](checkpoints.md). "
             "Seconds sum request times including tunnel latency and exclude loading and switching.", "",
             "| Pipeline | Fields | Non-null | Value | Citation | Verdict | All nine | Invalid calls | Seconds |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, seconds in times.items():
        totals = counts(list(rows.values()), name)
        fields = ["All fields", "Non-null fields", "value", "evidence_source", "verdict", "All nine in one test"]
        invalid = sum(len(r[name]["invalid"]) for r in rows.values())
        lines.append(f"| {name} | " + " | ".join(totals[f] for f in fields) +
                     f" | {invalid} | {seconds:.1f} |")
    lines += ["", "## Staged verdicts", "",
              "| Test | Reference | Qwen | Mistral | Hybrid | Hybrid field mismatches |",
              "|---|---|---|---|---|---|"]
    for key, row in rows.items():
        verdicts = [row[name]["answer"].get("verdict") or "Missing"
                    for name in ("Qwen staged", "Mistral staged", "Hybrid")]
        missed = [field for field, ok in row["Hybrid"]["matches"].items() if not ok]
        lines.append(f"| {key} | {row['expected']['verdict']} | " + " | ".join(verdicts) +
                     f" | {', '.join(missed) or 'None'} |")
    lines += ["", "## Hybrid field agreement", ""]
    for field in next(iter(rows.values()))["expected"]:
        lines.append(f"- {field} {sum(row['Hybrid']['matches'][field] for row in rows.values())}/6")
    lines += ["", "The reference uses AI-assisted judgments without independent scientific review. The six cases share data, "
              "and model selection used earlier results on these same cases. No free-text rationale receives a score.",
              "", "[Recorded calls and flags](hybrid.json) · [Protocol](README.md#hybrid-experiment)"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    record = load(ARCHIVE)
    if args.verify:
        verify(record)
    report = render(record)
    if args.check or args.verify:
        if report != (HERE / "hybrid.md").read_text(encoding="utf-8"):
            raise SystemExit("Hybrid report changed")
        print("Verified hybrid report" + (" and all requests." if args.verify else "."))
    else:
        print(report, end="")
