"""Replay the comparison and its small, display-only summary without a model or PDFs."""
import argparse
import json
from pathlib import Path

from experiments.pilot.metrics import canonical
from experiments.pilot.protocol import DATA, read, reference, sha, verify_freeze
from .protocol import CONDITIONS, parse
from .retrieve import HERE
from .run import configuration


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def covering(spans, target):
    page, first, last = target
    return [label for label, row in spans.items()
            if row["page"] == page and row["first"] <= first <= last <= row["last"]]


def expected_fields(target):
    regression = target["statistic"] == "R2"
    return dict(design="experimental" if target["inference"] == "treatment" else "observational",
                statistic=target["statistic"], value=target["value"],
                statistic_unit="unitless" if regression else target["unit"],
                response_unit=target["unit"] if regression else None, n=target["n"], p=target["p"],
                evidence_source=True, verdict=target["verdict"])


def evaluate(calls, expected, citations):
    answer, invalid = {}, []
    for stage, call in calls.items():
        row = parse(stage, call)
        if row is None:
            invalid.append(stage)
        else:
            answer.update(row)
    matches = {}
    for field, value in expected.items():
        actual = answer.get(field)
        if field == "evidence_source":
            matches[field] = actual in citations
        else:
            matches[field] = field in answer and canonical(field, actual) == canonical(field, value)
    return dict(answer=answer, matches=matches, invalid=invalid)


def compare(run):
    plan = load(HERE / "plan.json")
    targets = load(HERE / "targets.json")
    if run["config"] != configuration(plan, load(DATA / "manifest.json")):
        raise ValueError("The archived plan, source editions, model or inference code differ")
    gold = read("reference.json")
    # Preserve the exact trial edition while checking every scored field in the current release.
    if sha(HERE.parent / "pilot/studies-1.3.0.json") != verify_freeze()["records"]:
        raise ValueError("The archived pilot dataset differs from the frozen edition.")
    if reference() != gold:
        raise ValueError("The application differs from the pilot reference. Review the evaluation targets.")
    if not (gold.keys() == plan.keys() == targets.keys() == run["cases"].keys()):
        raise ValueError("Incomplete or unexpected task inventory")
    scores = {}
    for key, target in targets.items():
        case = run["cases"][key]
        if case.keys() != {"spans", *CONDITIONS} or target["result"][0] != gold[key]["page"]:
            raise ValueError(f"{key}: check cases and result page")
        citations = covering(case["spans"], target["result"])
        context = covering(case["spans"], target["context"])
        expected = expected_fields(gold[key])
        row = scores[key] = dict(target=target, citations=citations, context=context, expected=expected)
        for condition, stages in CONDITIONS.items():
            calls = case[condition]["calls"]
            if set(stages) != calls.keys():
                raise ValueError(f"{key}: missing or extra call in {condition}")
            row[condition] = evaluate(calls, expected, citations)
    return scores


def plot_sources(plot):
    if isinstance(plot, dict):
        if "$result" in plot:
            yield plot["$result"].split(".")[0]
        for value in plot.values():
            yield from plot_sources(value)
    elif isinstance(plot, list):
        for value in plot:
            yield from plot_sources(value)


def browser_summary(scores):
    results = load(DATA / "processed/results.json")
    summary = {}
    for study in load(DATA / "annotations/records.json")["studies"]:
        sid = study["id"]
        for test in study["tests"]:
            key = sid + "/" + test["id"]
            row = scores[key]
            sources = []
            names = set(plot_sources(test["E"]["plot"]))
            for name in sorted(names, key=lambda k: results[sid][k]["first"]):
                span = results[sid][name]
                sources.append({k: span[k] for k in ("source", "first", "last")})
            if not sources or any(s["source"] not in test["E"]["refs"] for s in sources):
                raise ValueError(f"{key}: check numerical sources against the evidence citations")
            summary[key] = dict(sources=sources, choice=row["target"]["choice"],
                                fields=len(row["expected"]), statistic=row["expected"]["statistic"],
                                expected=row["expected"]["value"])
            for condition in CONDITIONS:
                scored = row[condition]
                summary[key][condition] = dict(correct=sum(scored["matches"].values()),
                                               incomplete=bool(scored["invalid"]),
                                               statistic=scored["answer"].get("statistic"),
                                               verdict=scored["answer"].get("verdict"),
                                               value=scored["answer"].get("value"))
    body = json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False)
    return f"// Generated by experiments.staged.score from the archived trial.\nconst extraction = {body};\n"


def span_link(pdf, span):
    page, first, last = span
    lines = f"{first}–{last}" if first != last else str(first)
    return f"[p. {page}, L{lines}]({pdf}#page={page})"


def counts(rows, condition):
    results = {field: [] for field in rows[0]["expected"]}
    results.update({"All fields": [], "Non-null fields": [], "Required nulls": [], "All nine in one test": []})
    for row in rows:
        matches = row[condition]["matches"]
        results["All nine in one test"].append(all(matches.values()))
        for field, correct in matches.items():
            subset = "Required nulls" if row["expected"][field] is None else "Non-null fields"
            results[field].append(correct)
            results[subset].append(correct)
            results["All fields"].append(correct)
    return {name: f"{sum(checks)}/{len(checks)}" for name, checks in results.items()}


def render(run, scores, checksum):
    cases = run["cases"]
    studies = {s["id"]: s for s in load(DATA / "processed/studies.json")["studies"]}
    fields = list(next(iter(scores.values()))["expected"])
    conditions = list(CONDITIONS)
    rows = list(scores.values())
    lines = ["# Can Qwen recover the result behind each comparison?", "",
             "One combined request and three successive requests received the same excerpts per test. "
             "The scores measure agreement with the AI-assisted EcoAIRE 1.3.0 dataset, which has no independent scientific review.", "",
             "## Retrieval", "",
             "A hit requires a single excerpt to cover the indicated lines on the PDF page. "
             "The second span checks one additional fact needed to read the result. "
             "Letters identify retrieved excerpts. A dash indicates missing coverage.", "",
             "| Test | Result | Hit | Context or measurement | Hit | Check |", "|---|---|---|---|---|---|"]
    for key, row in scores.items():
        pdf = studies[key.split("/")[0]]["pdf"]
        target = row["target"]
        lines.append(f"| {key} | {span_link(pdf, target['result'])} | {', '.join(row['citations']) or '—'} "
                     f"| {span_link(pdf, target['context'])} | {', '.join(row['context']) or '—'} | {target['check']} |")
    lines += ["", f"The search located {sum(bool(r['citations']) for r in rows)}/{len(rows)} result spans "
              f"and {sum(bool(r['context']) for r in rows)}/{len(rows)} additional spans.", "",
              "## Agreement with the app", "",
              "Each row counts matches. Missing or invalid calls get no credit for their fields. "
              "The p-value operator matters. A citation match means the excerpt covers the target lines. "
              "Free-text predictions, variables, sample descriptions and reasons require review.", "",
              "| Check | Single | Staged |", "|---|---:|---:|"]
    single, staged = (counts(rows, condition) for condition in conditions)
    for field in single:
        lines.append(f"| {field} | {single[field]} | {staged[field]} |")
    lines += ["", "## By test", "", "The last column names fields that differed from the reference. "
              "The target is one statistic per test. The app preserves companion analyses.", "",
              "| Test | Run | Matches | Value | Verdict | Differences |", "|---|---|---:|---:|---|---|"]
    for key, row in scores.items():
        ref = row["expected"]
        lines.append(f"| **{key}** | Reference | | {ref['value']} | {ref['verdict']} | |")
        for condition in conditions:
            scored = row[condition]
            mismatches = [k for k, match in scored["matches"].items() if not match]
            answer = scored["answer"]
            label = f"{condition} (incomplete)" if scored["invalid"] else condition
            lines.append(f"| | {label} | {sum(scored['matches'].values())}/{len(fields)} "
                         f"| {json.dumps(answer.get('value'))} | {answer.get('verdict') or '—'} "
                         f"| {', '.join(mismatches) or '—'} |")
    lines += ["", "## Work per condition", "", "| Run | Calls | Invalid calls | Prompt tokens | Generated tokens |",
              "|---|---:|---:|---:|---:|"]
    for condition in conditions:
        calls = [call for case in cases.values() for call in case[condition]["calls"].values()]
        invalid = sum(len(row[condition]["invalid"]) for row in rows)
        lines.append(f"| {condition} | {len(calls)} | {invalid} | "
                     f"{sum(c['usage']['prompt_tokens'] for c in calls)} | "
                     f"{sum(c['usage']['completion_tokens'] for c in calls)} |")
    lines += ["", "[Protocol and interpretation](README.md) · [Raw calls and spans](run.json) · "
              "[Scoring targets](targets.json)", "", f"Run SHA-256 `{checksum}`"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--run", type=Path, help="Score another run of the same protocol")
    args = parser.parse_args()
    path = args.run or HERE / "run.json"
    run = load(path)
    scores = compare(run)
    report = render(run, scores, sha(path))
    if args.check or args.write:
        outputs = {HERE / "results.md": report, DATA / "methods.js": browser_summary(scores)}
        for target, body in outputs.items():
            if args.check:
                if target.read_text(encoding="utf-8") != body:
                    raise SystemExit(f"{target.name} differs from the archived trial")
            else:
                target.write_text(body, encoding="utf-8")
        print("Checked the trial report and browser summary." if args.check else "Generated both summaries.")
    else:
        print(report, end="")
