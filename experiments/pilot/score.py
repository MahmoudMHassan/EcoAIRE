"""Generate Markdown from frozen responses without loading papers, model, or live app."""
import argparse
import json
from pathlib import Path
from .protocol import HERE, CONDITIONS, read, sha, verify_freeze
from .metrics import evaluate


def responses(directory):
    lock = verify_freeze()
    model = read("model.json")["sha256"]
    expected = {(key,c) for key in read("reference.json") for c in CONDITIONS}
    found = {}
    for path in sorted(directory.glob("*.json")):
        row = read(path.resolve())
        pair = row["key"], row["condition"]
        if pair not in expected or pair in found:
            raise ValueError(f"{path}: unexpected or duplicate task")
        if row["model"] != model or row["prompt"] != lock["prompts"][pair[0]][pair[1]]:
            raise ValueError(f"{path}: prompt or model mismatch")
        found[pair] = row
    if expected != found.keys():
        raise ValueError(f"Missing outputs: {sorted(expected-found.keys())}")
    if directory.resolve() == (HERE/"outputs").resolve():
        if {p.name:sha(p) for p in directory.glob("*.json")} != read("outputs.sha256.json"):
            raise ValueError("Archived response changed")
    return found


def render(directory):
    records = responses(directory)
    gold = read("reference.json")
    results = {pair:evaluate(row,gold[pair[0]]) for pair,row in records.items()}
    lines = ["# Paired extraction scores", "",
             "This exploratory comparison measures agreement with six AI-assisted records that lack independent scientific review.",
             "Each pair shows **zero-shot / one-shot** as separate fractions. A dash means no eligible fields.",
             "Counts include correct nulls. Missed, unsupported and invalid count errors. Lower is better for these three.", ""]
    def fraction(keys, condition, metric):
        pairs = [results[(k,condition)][0][metric] for k in keys]
        n, total = map(sum,zip(*pairs))
        return f"{n}/{total}" if total else "—"

    def both(keys, metric):
        return " → ".join(fraction(keys,c,metric) for c in CONDITIONS)

    groups = [list(gold)] + [[k for k in gold if k.startswith(sid+"/")] for sid in ("capers","gu","leprieur")]
    lines += ["| Metric | All | Capers | Gu | Leprieur |","|---|---|---|---|---|"]
    for metric in ("exact","reported","unavailable","complete","all_correct","missed","unsupported","invalid",
                   *next(iter(gold.values()))):
        lines.append("| "+metric+" | "+" | ".join(both(keys,metric) for keys in groups)+" |")
    lines += ["","**Exact** counts all nine fields. **Reported** scores non-null targets. **Unavailable** scores required nulls. "
              "**Complete** counts populated non-null targets regardless of correctness. **All_correct** requires every field. "
              "**Missed** counts invalid responses or missing statistic/value. **Unsupported** counts unwarranted causal claims.",
              "", "## Matched tasks", "", "| Test | Exact fields | Fixed by example | Lost with example |", "|---|---|---|---|"]
    for k in gold:
        z,o = (results[k,c][1] for c in CONDITIONS)
        fixed = ", ".join(sorted(z.keys()-o.keys())) or "—"
        lost = ", ".join(sorted(o.keys()-z.keys())) or "—"
        lines.append(f"| {k} | {both([k],'exact')} | {fixed} | {lost} |")
    lines += ["", "## Disagreements", "", "Every listed difference was detected by reference comparison. "
              "The last column indicates whether structural validation also rejected the response.",
              "", "| Test | Condition | Field | Reference | Returned | Schema or finish failure |", "|---|---|---|---|---|---|"]
    for k in gold:
        for c in CONDITIONS:
            for field, err in results[k,c][1].items():
                a,b = (json.dumps(err[x],ensure_ascii=False).replace("|","&#124;") for x in ("expected","actual"))
                flag = "yes" if err["schema_flag"] else "no"
                lines.append(f"| {k} | {c} | {field} | `{a}` | `{b}` | {flag} |")
    lines += ["","## Local inference usage","", "| Condition | Prompt tokens | Generated tokens | Seconds |","|---|---|---|---|"]
    for c in CONDITIONS:
        rows = [records[k,c] for k in gold]
        counts = [sum(r["usage"][f] for r in rows) for f in ("prompt_tokens","completion_tokens")]
        lines.append(f"| {c} | {counts[0]} | {counts[1]} | {sum(r['seconds'] for r in rows):.2f} |")
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--outputs",type=Path,default=HERE/"outputs")
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    report = render(args.outputs)
    if args.check:
        if report != (HERE/"results.md").read_text(encoding="utf-8"):
            raise SystemExit("Pilot results differ from the saved report")
        print("Replayed 12 saved responses. Report matches.")
    else:
        print(report,end="")
